from django.db import migrations


def create_admin(apps, schema_editor):
    Admin = apps.get_model('adminapp', 'Admin')
    if not Admin.objects.filter(username='admin').exists():
        Admin.objects.create(username='admin', email='admin@example.com', password='admin123')


def delete_admin(apps, schema_editor):
    Admin = apps.get_model('adminapp', 'Admin')
    Admin.objects.filter(username='admin', email='admin@example.com').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('adminapp', '0014_faq'),
    ]

    operations = [
        migrations.RunPython(create_admin, delete_admin),
    ]
