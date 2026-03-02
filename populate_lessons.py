import os, django
import sys

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sign.settings')
django.setup()

from adminapp.models import Category, Lesson
from ai_core.landmark_processor import LandmarkProcessor
from django.core.files import File

# Get or create categories
alpha_cat, _ = Category.objects.get_or_create(name='Alphabets', defaults={'description': 'Learn ASL Alphabets', 'number': 1})
num_cat, _ = Category.objects.get_or_create(name='Numbers', defaults={'description': 'Learn ASL Numbers', 'number': 2})

# Clear old auto-generated A/B tests if any
Lesson.objects.filter(name__in=['A', 'B'], description__in=['Letter A', 'Letter B']).delete()

media_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'media', 'lesson_images')

print('Adding Alphabet lessons...')
for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    img_name = f'sign_{letter.lower()}.png'
    img_path = os.path.join(media_dir, img_name)
    if os.path.exists(img_path):
        with open(img_path, 'rb') as f:
            img_bytes = f.read()
            landmarks = LandmarkProcessor.extract_landmarks(img_bytes)
            
            lesson, created = Lesson.objects.get_or_create(
                name=letter, 
                category=alpha_cat,
                defaults={'description': f'Learn how to sign the letter {letter}', 'landmark_data': landmarks}
            )
            if created:
                lesson.image.name = f'lesson_images/{img_name}'
                lesson.save()
                print(f'- Added {letter} (Landmarks mapped: {bool(landmarks)})')
            else:
                print(f'- Exists {letter}')

print('\nAdding Number lessons...')
for num in range(1, 11):
    img_name = f'asl_num_{num}.png'
    img_path = os.path.join(media_dir, img_name)
    if os.path.exists(img_path):
        with open(img_path, 'rb') as f:
            img_bytes = f.read()
            landmarks = LandmarkProcessor.extract_landmarks(img_bytes)
            
            lesson, created = Lesson.objects.get_or_create(
                name=str(num), 
                category=num_cat,
                defaults={'description': f'Learn how to sign the number {num}', 'landmark_data': landmarks}
            )
            if created:
                lesson.image.name = f'lesson_images/{img_name}'
                lesson.save()
                print(f'- Added Number {num} (Landmarks mapped: {bool(landmarks)})')
            else:
                print(f'- Exists Number {num}')

print('Done!')
