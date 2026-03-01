import os
import django
from random import choice, sample
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sign.settings')
django.setup()

from adminapp.models import Category, Quiz, QuizQuestion, QuizOption

# Clear existing to avoid duplicates if rerun
Quiz.objects.all().delete()
Category.objects.all().delete()

# Create Categories
cat_alpha = Category.objects.create(name='Alphabets', description='Sign Language Alphabets')
cat_nums = Category.objects.create(name='Numbers', description='Sign Language Numbers')

# Create Quizzes
quiz_alpha = Quiz.objects.create(title='Alphabets Quiz', description='Test your knowledge of the alphabet signs.', category=cat_alpha)
quiz_nums = Quiz.objects.create(title='Numbers Quiz', description='Test your knowledge of number signs.', category=cat_nums)

alphabets = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
# Choose 10 random
selected_alphabets = sample(alphabets, 10)

numbers = ['1', '2', '3', '4', '5', '6', '7', '9', '10']

def create_question(quiz, correct_val, all_vals, img_path):
    text = f"What sign is shown in this image?"
    question = QuizQuestion.objects.create(quiz=quiz, text=text, image=img_path)
    
    options = [correct_val]
    wrong_options = [v for v in all_vals if v != correct_val]
    options.extend(sample(wrong_options, 3))
    random.shuffle(options)
    
    for opt in options:
        QuizOption.objects.create(
            question=question,
            text=f"Sign {opt.upper()}",
            is_correct=(opt == correct_val)
        )

for letter in selected_alphabets:
    img_path = f"lesson_images/sign_{letter}.png"
    create_question(quiz_alpha, letter, alphabets, img_path)

for num in numbers:
    img_path = f"lesson_images/asl_num_{num}.png"
    create_question(quiz_nums, num, numbers, img_path)

print(f"Added {quiz_alpha.questions.count()} alphabet questions.")
print(f"Added {quiz_nums.questions.count()} number questions.")
