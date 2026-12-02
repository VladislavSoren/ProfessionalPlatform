from my_projects.client import PredictionServiceError, get_prediction_by_req
import base64
import io
import os

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from config import CONFIG_OBJECT
from my_projects.forms import ImageCarNumDetectForm

from PIL import Image

from my_projects.views.support_funcs import get_template_names_dict
from pro_platform.settings import BASE_DIR


# make by just request


#
def image_bytes_to_str(im_path):
    with open(im_path, mode="rb") as file:
        image_bytes = file.read()
    image_str = base64.encodebytes(image_bytes).decode("utf-8")
    return image_str


def show_input_image(image_bytes):
    image = Image.open(io.BytesIO(image_bytes))
    image.show()


def save_tagged_image(image_bytes, path_tagged_image: str):
    image = Image.open(io.BytesIO(image_bytes))
    image.save(path_tagged_image)


@login_required
def image_request(request):
    if request.method == "POST":
        form = ImageCarNumDetectForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()

            # Getting the current instance object to display in the template
            image_object = form.instance

            # Getting path for saving input image
            path_input_image = image_object.InputImage.url
            path_input_image_abs = (
                BASE_DIR / path_input_image[1:]
            )  # ignore first "/" in image path

            # serialization
            json_out = {}
            json_out["user"] = request.user.username
            json_out["image"] = image_bytes_to_str(path_input_image_abs)
            image_name = os.path.basename(path_input_image_abs)
            json_out["image_name"] = image_name

            # sending image to service and receiving  response with tagged image
            try:
                json_input: dict = get_prediction_by_req(
                    f"{CONFIG_OBJECT.API_CAR_NUM_URL}/image",
                    json_out,
                    expected_fields=("tagged_image", "detected_number"),
                )
            except PredictionServiceError as error:
                form.add_error(None, str(error))
                return render(
                    request,
                    "my_projects/car_num_det_try.html",
                    {"form": form},
                    status=503,
                )

            #  deserialization
            image_bytes = base64.b64decode(json_input["tagged_image"])
            detected_number = json_input["detected_number"][0]

            # create images_tagged dir if it doesnt exist
            path_tagged_dir = BASE_DIR / "media" / "images_tagged"
            if not os.path.exists(path_tagged_dir):
                os.makedirs(path_tagged_dir)

            # absolute path
            path_tagged_image = path_tagged_dir / image_name
            save_tagged_image(image_bytes, path_tagged_image)

            # relative path
            path_tagged_image_for_form = f"""/media/images_tagged/{image_name}"""

            return render(
                request,
                "my_projects/car_num_det_try.html",
                {
                    "form": form,
                    "image_object": image_object,
                    "path_tagged_image": path_tagged_image_for_form,
                    "detected_number": detected_number,
                },
            )
    else:
        form = ImageCarNumDetectForm()

    return render(request, "my_projects/car_num_det_try.html", {"form": form})


def render_about(request: HttpRequest):
    description_dir = (
        BASE_DIR
        / "my_projects"
        / "templates"
        / "my_projects"
        / "car_num_det_about_files"
    )

    template_names_dict = get_template_names_dict(description_dir)

    return render(
        request,
        "my_projects/car_num_det_about.html",
        template_names_dict,
    )


def download_image_for_predict(request: HttpRequest) -> HttpResponse:
    image_path = BASE_DIR / "media_for_tests" / "images" / "img_car_num.jpeg"

    with open(image_path, "rb") as f:
        return HttpResponse(
            f.read(),
            content_type="image/jpeg",
            headers={"Content-Disposition": 'attachment; filename="image_test.jpg"'},
        )
