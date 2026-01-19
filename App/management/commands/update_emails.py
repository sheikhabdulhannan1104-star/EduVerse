"""
Django management command to update all User and Teacher emails to *.lhr@rootsivy.edu.pk.
.lhr@rootsivy.edu.pk must always be present in all student and teacher emails.

Usage:
  python manage.py update_emails
  python manage.py update_emails --dry-run   # preview only, no DB changes

To apply on production, run against the prod DB, e.g.:
  railway run python manage.py update_emails
  heroku run python manage.py update_emails
"""

import re
import os
import shutil

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.conf import settings

from App.models import Teacher


# Emails must match this to be left unchanged
LHR_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]*\.lhr@rootsivy\.edu\.pk$', re.I)


def to_lhr_email_user(user):
    """Derive username.lhr@rootsivy.edu.pk from User. Ensures uniqueness via username (or pk if conflict)."""
    safe = re.sub(r'[^a-zA-Z0-9._%+-]', '.', (user.username or '')).strip('.')
    if not safe:
        safe = f'user{user.pk}'
    base = safe[:-4] if safe.lower().endswith('.lhr') else safe
    base = base.rstrip('.') or safe
    new = f'{base}.lhr@rootsivy.edu.pk'
    if User.objects.filter(email=new).exclude(pk=user.pk).exists():
        new = f'{base}.{user.pk}.lhr@rootsivy.edu.pk'
    return new


def to_lhr_email_teacher(teacher):
    """Derive *.lhr@rootsivy.edu.pk from Teacher email or name. Handles duplicates."""
    if teacher.email and '@' in teacher.email:
        local = (teacher.email or '').split('@')[0].strip()
    else:
        local = slugify(teacher.name) if teacher.name else ''
    if not local:
        local = f'teacher{teacher.pk}'
    base = re.sub(r'[^a-zA-Z0-9._%+-]', '.', local).strip('.')
    if base.lower().endswith('.lhr'):
        base = base[:-4].rstrip('.') or f'teacher{teacher.pk}'
    if not base:
        base = f'teacher{teacher.pk}'
    new = f'{base}.lhr@rootsivy.edu.pk'
    if Teacher.objects.filter(email=new).exclude(pk=teacher.pk).exists():
        new = f'{base}.{teacher.pk}.lhr@rootsivy.edu.pk'
    return new


class Command(BaseCommand):
    help = 'Update all User and Teacher emails to *.lhr@rootsivy.edu.pk and clear ChromaDB cache'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Preview changes only, do not modify the database',
        )

    def handle(self, *args, **options):
        dry_run = options.get('dry_run', False)
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN: no database changes will be made.'))

        # --- Teachers ---
        teachers_updated = 0
        for t in Teacher.objects.all():
            if LHR_PATTERN.match(t.email or ''):
                continue
            new_email = to_lhr_email_teacher(t)
            old_email = t.email or '(empty)'
            if dry_run:
                self.stdout.write(f'[DRY-RUN] Teacher {t.name}: {old_email} -> {new_email}')
            else:
                t.email = new_email
                t.save()
                self.stdout.write(self.style.SUCCESS(f'Updated Teacher {t.name}: {old_email} -> {new_email}'))
            teachers_updated += 1

        self.stdout.write(self.style.SUCCESS(f'\nTotal teachers updated: {teachers_updated}'))

        # --- Users ---
        users_updated = 0
        for u in User.objects.all():
            if LHR_PATTERN.match(u.email or ''):
                continue
            new_email = to_lhr_email_user(u)
            old_email = u.email or '(empty)'
            if dry_run:
                self.stdout.write(f'[DRY-RUN] User {u.username}: {old_email} -> {new_email}')
            else:
                u.email = new_email
                u.save()
                self.stdout.write(self.style.SUCCESS(f'Updated User {u.username}: {old_email} -> {new_email}'))
            users_updated += 1

        self.stdout.write(self.style.SUCCESS(f'Total users updated: {users_updated}'))

        # --- ChromaDB ---
        if not dry_run:
            chroma_path = os.path.join(settings.BASE_DIR, 'chroma_db')
            if os.path.exists(chroma_path):
                try:
                    shutil.rmtree(chroma_path)
                    self.stdout.write(self.style.SUCCESS('\nChromaDB cache cleared. It will reload from updated cs_qa.txt on next chatbot query.'))
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'\nCould not clear ChromaDB: {e}'))
            else:
                self.stdout.write('\nChromaDB directory does not exist yet.')
        else:
            self.stdout.write('\n[DRY-RUN] ChromaDB not cleared.')

        self.stdout.write(self.style.SUCCESS('\n✅ Email update complete!'))
