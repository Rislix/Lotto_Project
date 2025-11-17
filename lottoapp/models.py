from django.db import models
from django.utils import timezone

class Round(models.Model):
    
    round_number = models.IntegerField(unique=True, verbose_name="회차 번호")
    winning_numbers = models.JSONField(verbose_name="당첨 번호 (6개)")
    def __str__(self):
        return f"{self.round_number}회차 - {self.winning_numbers}"

class Ticket(models.Model):

    user_name = models.CharField(max_length=100, verbose_name="사용자 이름") 
    selected_numbers = models.JSONField(verbose_name="선택 번호 (6개)") 
    round = models.ForeignKey(Round, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="회차") 
    match_rank = models.CharField(max_length=50, default="미추첨", verbose_name="등수")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user_name} - {self.round.round_number if self.round else '미지정'}회차"
