from unittest.mock import patch
from django.contrib.auth.models import User
from django.db import transaction
from django.test import TestCase
from shop_projects.models import Category, Project, Order


class OrderNotificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="notification-test")
        category = Category.objects.create(name="test", description="test")
        self.project = Project.objects.create(
            name="demo", price=100, description="demo", category=category
        )
        self.order = Order.objects.create(user=self.user, promocode="")

    def test_notification_waits_for_commit(self):
        with patch("shop_projects.signals.notify_order_saved.delay") as send:
            with self.captureOnCommitCallbacks(execute=False) as callbacks:
                self.order.projects.add(self.project)
                send.assert_not_called()
            self.assertEqual(len(callbacks), 1)
            callbacks[0]()
            send.assert_called_once()

    def test_rolled_back_order_does_not_notify(self):
        with patch("shop_projects.signals.notify_order_saved.delay") as send:
            with self.captureOnCommitCallbacks(execute=True):
                try:
                    with transaction.atomic():
                        self.order.projects.add(self.project)
                        raise RuntimeError("rollback")
                except RuntimeError:
                    pass
            send.assert_not_called()
