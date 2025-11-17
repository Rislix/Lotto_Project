import random
from django.shortcuts import render, redirect
from django.db import IntegrityError
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Ticket, Round

def calculate_rank(ticket_numbers, winning_numbers):

    if not winning_numbers:
        return "미추첨" 

    matched_count = len(set(ticket_numbers) & set(winning_numbers))

    if matched_count == 6:
        return "1등"
    elif matched_count == 5:
        return "2등"
    elif matched_count == 5:
        return "3등"
    elif matched_count == 4:
        return "4등"
    elif matched_count == 3:
        return "5등"
    else:
        return "미당첨"

def home(request):

    return render(request, 'lottoapp/home.html')

def purchase_ticket(request):
   
    latest_round = Round.objects.order_by('-round_number').first()
    context = {'latest_round': latest_round}

    if request.method == 'POST':
        user_name = request.POST.get('user_name')
        action = request.POST.get('action')
        
        selected_numbers = []

        if action == 'auto':
            # 자동 생성 로직
            selected_numbers = sorted(random.sample(range(1, 46), 6))
        
        elif action == 'manual':
            # 수동 입력 로직
            try:
                nums_str = request.POST.getlist('manual_numbers')
                selected_numbers = sorted([int(n) for n in nums_str if n.isdigit()])
                
                if len(selected_numbers) != 6 or len(set(selected_numbers)) != 6:
                    context['error'] = '1~45 사이의 중복되지 않는 숫자 6개를 선택해야 함'
                    return render(request, 'lottoapp/ticket.html', context)
                if any(n < 1 or n > 45 for n in selected_numbers):
                    context['error'] = '1에서 45 사이여야 함'
                    return render(request, 'lottoapp/ticket.html', context)
            except (ValueError, TypeError):
                context['error'] = '유효한 숫자를 입력해야함'
                return render(request, 'lottoapp/ticket.html', context)
        
        if not user_name:
            context['error'] = '이름을 입력해야함'
            return render(request, 'lottoapp/ticket.html', context)

        if selected_numbers and latest_round:
            
            ticket = Ticket.objects.create(
                user_name=user_name,
                selected_numbers=selected_numbers,
                round=latest_round
            )
          
            return redirect('my_results', ticket_id=ticket.id)
        elif not latest_round:
            context['error'] = '아직 생성된 추첨 회차가 없음'
        
    return render(request, 'lottoapp/ticket.html', context)


def my_results(request, ticket_id):
   
    try:
        ticket = Ticket.objects.get(id=ticket_id)
        winning_data = None
        
        if ticket.round and ticket.round.winning_numbers:
            
            rank = calculate_rank(
                ticket.selected_numbers,
                ticket.round.winning_numbers,
            )
            ticket.match_rank = rank
            ticket.save() 
            
            winning_data = {
                'numbers': ticket.round.winning_numbers,
            }
        
        context = {
            'ticket': ticket,
            'winning_data': winning_data
        }
        return render(request, 'lottoapp/results.html', context)

    except Ticket.DoesNotExist:
        return redirect('home') 

def search_results(request):
    
    user_name = request.GET.get('user_name')
    tickets = []
    if user_name:
        tickets = Ticket.objects.filter(user_name=user_name).order_by('-created_at')
    
        for ticket in tickets:
             if ticket.round and ticket.round.winning_numbers and ticket.match_rank == "미추첨":
                rank = calculate_rank(
                    ticket.selected_numbers,
                    ticket.round.winning_numbers,
                    ticket.round.bonus_number
                )
                ticket.match_rank = rank
                ticket.save()

    context = {
        'user_name': user_name,
        'tickets': tickets
    }
    return render(request, 'lottoapp/search_results.html', context)

def is_admin(user):
   
    return user.is_superuser

@user_passes_test(is_admin) # 슈퍼유저만 접근 가능
def admin_dashboard(request):
    
    all_rounds = Round.objects.order_by('-round_number')
    all_tickets = Ticket.objects.order_by('-created_at')
    
    # 등수 통계 
    rank_stats = {
        '1등': Ticket.objects.filter(match_rank='1등').count(),
        '2등': Ticket.objects.filter(match_rank='2등').count(),
        '3등': Ticket.objects.filter(match_rank='3등').count(),
        '4등': Ticket.objects.filter(match_rank='4등').count(),
        '5등': Ticket.objects.filter(match_rank='5등').count(),
        '미당첨': Ticket.objects.filter(match_rank='미당첨').count(),
        '미추첨': Ticket.objects.filter(match_rank='미추첨').count(),
    }

    context = {
        'all_rounds': all_rounds,
        'all_tickets': all_tickets,
        'rank_stats': rank_stats,
    }
    return render(request, 'lottoapp/admin_dashboard.html', context)


@user_passes_test(is_admin)
def draw_winning_numbers(request):
    
    if request.method == 'POST':
        round_number_str = request.POST.get('round_number')
        action = request.POST.get('action')
        
        if not round_number_str:
            return redirect('admin')
            
        round_number = int(round_number_str)

        try:
            winning_numbers = []
            bonus_number = None

            if action == 'auto_draw':
                
                numbers = random.sample(range(1, 46), 6)
                winning_numbers = sorted(numbers[:6]) 

            elif action == 'manual_draw':
                nums_str = request.POST.getlist('manual_win_numbers')
               
                winning_numbers = sorted([int(n) for n in nums_str if n.isdigit()])

                if (len(winning_numbers) != 6 or len(set(winning_numbers)) != 6 or
                    any(n < 1 or n > 45 for n in winning_numbers)):
                    
                    return redirect('admin_dashboard')

            # 새 회차 생성 및 저장
            new_round = Round.objects.create(
                round_number=round_number,
                winning_numbers=winning_numbers,
            )

            tickets_to_update = Ticket.objects.filter(round=new_round)
            for ticket in tickets_to_update:
                rank = calculate_rank(
                    ticket.selected_numbers,
                    winning_numbers,
                )
                ticket.match_rank = rank
                ticket.save()

        except IntegrityError:
            pass 
        except (ValueError, TypeError):
            pass

    return redirect('admin')
