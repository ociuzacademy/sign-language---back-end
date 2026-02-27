from django.db import models

# Create your models here.
class Tbl_User(models.Model):
    username = models.CharField(max_length=20)
    email = models.EmailField(max_length=50, unique=True)
    phone = models.CharField(max_length=50)
    password = models.CharField(max_length=50)
    place = models.CharField(max_length=100, null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)
    
    # Vitality & Streaks
    current_streak = models.IntegerField(default=0)
    total_xp = models.IntegerField(default=0)
    gem_count = models.IntegerField(default=0)
    lives_remaining = models.IntegerField(default=5)
    last_checkin = models.DateField(null=True, blank=True)
    daily_xp_goal = models.IntegerField(default=50)
    today_xp = models.IntegerField(default=0)

    def __str__(self):
        return self.username

class Achievement(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    badge_image = models.ImageField(upload_to='badges/')
    criteria_type = models.CharField(max_length=50) # streak, xp, modules
    criteria_value = models.IntegerField()

    def __str__(self):
        return self.title

class UserAchievement(models.Model):
    user = models.ForeignKey(Tbl_User, on_delete=models.CASCADE)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'achievement')

class UserLevelProgress(models.Model):
    user = models.ForeignKey(Tbl_User, on_delete=models.CASCADE)
    level = models.ForeignKey('adminapp.Level', on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    score = models.IntegerField(default=0)
    last_attempt = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'level')


class UserAnswer(models.Model):
    user = models.ForeignKey(Tbl_User, on_delete=models.CASCADE)
    question = models.ForeignKey('adminapp.Question', on_delete=models.CASCADE)
    selected_option = models.IntegerField()
    answered_at = models.DateTimeField(auto_now_add=True)

class QuizAttempt(models.Model):
    user = models.ForeignKey(Tbl_User, on_delete=models.CASCADE)
    quiz = models.ForeignKey('adminapp.SignQuiz', on_delete=models.CASCADE)
    score = models.IntegerField()
    total_questions = models.IntegerField()
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} - {self.score}/{self.total_questions}"

class Feedback(models.Model):
    user = models.ForeignKey(Tbl_User, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

