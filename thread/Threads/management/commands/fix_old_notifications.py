from django.core.management.base import BaseCommand
from Threads.models import Notification, Reply, Like
from django.db.models import Q

class Command(BaseCommand):
    help = 'Fix old notifications to set the reply field for reply and like notifications.'

    def handle(self, *args, **options):
        updated_count = 0
        # Fix reply notifications
        reply_notifs = Notification.objects.filter(type='reply', reply__isnull=True, thread__isnull=False)
        for notif in reply_notifs:
            # Find the most recent reply by the sender to the thread
            reply = Reply.objects.filter(thread=notif.thread, author=notif.sender).order_by('-created_at').first()
            if reply:
                notif.reply = reply
                notif.save()
                updated_count += 1
        # Fix like notifications (for likes on replies)
        like_notifs = Notification.objects.filter(type='like', reply__isnull=True, thread__isnull=False)
        for notif in like_notifs:
            # Find a Like by the sender on a reply in this thread
            like = Like.objects.filter(user=notif.sender, reply__isnull=False, thread=notif.thread).first()
            if like and like.reply:
                notif.reply = like.reply
                notif.save()
                updated_count += 1
        self.stdout.write(self.style.SUCCESS(f'Updated {updated_count} notifications with reply references.')) 