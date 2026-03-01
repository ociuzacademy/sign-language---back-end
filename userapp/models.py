from django.db import models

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
    criteria_type = models.CharField(max_length=50) 
    criteria_value = models.IntegerField()

    def __str__(self):
        return self.title

class UserAchievement(models.Model):
    user = models.ForeignKey(Tbl_User, on_delete=models.CASCADE)
    achievement = models.ForeignKey(Achievement, on_delete=models.CASCADE)
    unlocked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'achievement')

class UserQuizAttempt(models.Model):
    user = models.ForeignKey(Tbl_User, on_delete=models.CASCADE)
    quiz = models.ForeignKey('adminapp.Quiz', on_delete=models.CASCADE)
    score = models.IntegerField()
    total_questions = models.IntegerField()
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title}"

class UserSurveyResponse(models.Model):
    user = models.ForeignKey(Tbl_User, on_delete=models.CASCADE)
    survey = models.ForeignKey('adminapp.Survey', on_delete=models.CASCADE)
    completed_at = models.DateTimeField(auto_now_add=True)

class UserSurveyAnswer(models.Model):
    response = models.ForeignKey(UserSurveyResponse, on_delete=models.CASCADE, related_name='answers')
    question = models.ForeignKey('adminapp.SurveyQuestion', on_delete=models.CASCADE)
    text_answer = models.TextField(null=True, blank=True)
    choice_answer = models.ForeignKey('adminapp.SurveyOption', on_delete=models.SET_NULL, null=True, blank=True)
    rating_answer = models.IntegerField(null=True, blank=True)

class Feedback(models.Model):
    user = models.ForeignKey(Tbl_User, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
