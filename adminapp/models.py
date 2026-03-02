from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone

class Admin(models.Model):
    username = models.CharField(max_length=20)
    email = models.EmailField(max_length=50)
    password = models.CharField(max_length=50)

class Category(models.Model):
    name = models.CharField(max_length=100, verbose_name="Category Name")
    image = models.ImageField(upload_to='category_images/', verbose_name="Category Image", null=True, blank=True)
    number = models.IntegerField(verbose_name="Category Number", null=True, blank=True)
    description = models.TextField(verbose_name="Category Description", null=True, blank=True)

    def __str__(self):
        return self.name

class Lesson(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='lesson_images/', null=True, blank=True)
    icon = models.ImageField(upload_to='lesson_icons/', null=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='lessons')
    landmark_data = models.JSONField(null=True, blank=True, verbose_name="Sign Landmark Data")

    def __str__(self):
        return self.name

class Quiz(models.Model):
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    title = models.CharField(max_length=200, verbose_name="Quiz Title")
    description = models.TextField(null=True, blank=True)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='easy')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class QuizQuestion(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField(verbose_name="Question Text")
    image = models.ImageField(upload_to='quiz_images/', null=True, blank=True)
    
    def __str__(self):
        return self.text[:50]

class QuizOption(models.Model):
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='options')
    text = models.TextField(blank=True, null=True)
    is_correct = models.BooleanField(default=False)
    image = models.ImageField(upload_to='quiz_option_images/', null=True, blank=True)

    def __str__(self):
        return f"Option for {self.question.id}"

class Survey(models.Model):
    title = models.CharField(max_length=200, verbose_name="Survey Title")
    description = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.title

class SurveyQuestion(models.Model):
    QUESTION_TYPES = [
        ('text', 'Text Answer'),
        ('choice', 'Multiple Choice'),
        ('rating', 'Rating (1-5)'),
    ]
    survey = models.ForeignKey(Survey, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField(verbose_name="Question Text")
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, default='text')
    
    def __str__(self):
        return self.text[:50]

class SurveyOption(models.Model):
    """Only used if SurveyQuestion type is 'choice'"""
    question = models.ForeignKey(SurveyQuestion, on_delete=models.CASCADE, related_name='options')
    text = models.CharField(max_length=255)

    def __str__(self):
        return self.text

class FAQ(models.Model):
    question = models.CharField(max_length=255)
    answer = models.TextField()
    
    def __str__(self):
        return self.question
