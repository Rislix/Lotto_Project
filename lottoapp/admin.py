from django.contrib import admin
from .models import Round, Ticket

@admin.register(Round)
class RoundAdmin(admin.ModelAdmin):
    list_display = ('round_number', 'winning_numbers', 'bonus_number', 'created_at')
    ordering = ('-round_number',)

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('user_name', 'round', 'selected_numbers', 'match_rank', 'created_at')
    list_filter = ('round', 'match_rank')
    search_fields = ('user_name',)
