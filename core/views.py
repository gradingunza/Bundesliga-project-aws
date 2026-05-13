import requests
from django.shortcuts import render, redirect
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required


# ========== LOGO PAR DÉFAUT ==========
DEFAULT_LOGO = "https://via.placeholder.com/80x80/111827/FFFFFF?text=FC"


# ========== DICTIONNAIRE DE SECOURS ==========
TEAM_LOGOS = {
    'FC Bayern München': 'https://crests.football-data.org/5.png',
    'Bayern Munich': 'https://crests.football-data.org/5.png',

    'Borussia Dortmund': 'https://crests.football-data.org/4.png',
    'Bayer 04 Leverkusen': 'https://crests.football-data.org/3.png',
    'Bayer Leverkusen': 'https://crests.football-data.org/3.png',

    'RB Leipzig': 'https://crests.football-data.org/721.png',
    'Eintracht Frankfurt': 'https://crests.football-data.org/19.svg',
    'VfB Stuttgart': 'https://crests.football-data.org/10.svg',
    '1. FC Union Berlin': 'https://crests.football-data.org/28.svg',

    'SC Freiburg': 'https://crests.football-data.org/17.svg',
    'VfL Wolfsburg': 'https://crests.football-data.org/11.svg',
    '1. FSV Mainz 05': 'https://crests.football-data.org/15.svg',
    'Borussia Mönchengladbach': 'https://crests.football-data.org/18.svg',

    '1. FC Köln': 'https://crests.football-data.org/1.png',
    'TSG 1899 Hoffenheim': 'https://crests.football-data.org/2.png',
    'Werder Bremen': 'https://crests.football-data.org/12.svg',
    'SV Werder Bremen': 'https://crests.football-data.org/12.svg',

    'FC Augsburg': 'https://crests.football-data.org/16.svg',
    'VfL Bochum 1848': 'https://crests.football-data.org/36.png',
    'SV Darmstadt 98': 'https://crests.football-data.org/55.svg',
    '1. FC Heidenheim 1846': 'https://crests.football-data.org/44.svg',

    'Hamburger SV': 'https://crests.football-data.org/7.png',
    'FC St. Pauli 1910': 'https://crests.football-data.org/20.png',
    'FC St. Pauli': 'https://crests.football-data.org/20.png',
}


def get_team_logo(team_name):
    """
    Cherche un logo dans le dictionnaire local.
    Si aucun logo n'est trouvé, retourne un logo par défaut.
    """
    if not team_name:
        return DEFAULT_LOGO

    if team_name in TEAM_LOGOS:
        return TEAM_LOGOS[team_name]

    clean_name = (
        team_name
        .replace("1. ", "")
        .replace("FC ", "")
        .replace("SV ", "")
        .replace("VfL ", "")
        .replace("VfB ", "")
        .replace("TSG ", "")
        .replace(" e.V.", "")
        .strip()
    )

    for key, logo in TEAM_LOGOS.items():
        if clean_name.lower() in key.lower() or key.lower() in clean_name.lower():
            return logo

    return DEFAULT_LOGO


# ========== INSCRIPTION ==========
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Bienvenue {user.username} ! Tu peux maintenant choisir ton club.")
            return redirect('home')

        for error in form.errors.values():
            messages.error(request, error)
    else:
        form = UserCreationForm()

    return render(request, 'core/register.html', {'form': form})


# ========== PROFIL ==========
@login_required
def profile(request):
    return render(request, 'core/profile.html', {
        'user': request.user,
        'favorite_team': request.session.get('favorite_team'),
    })


# ========== API FOOTBALL-DATA ==========
API_KEY = settings.FOOTBALL_API_KEY
HEADERS = {
    'X-Auth-Token': API_KEY
}


# ========== ÉQUIPES BUNDESLIGA ==========
TEAMS = {
    'Bayern Munich': 'FC Bayern München',
    'Borussia Dortmund': 'Borussia Dortmund',
    'Bayer Leverkusen': 'Bayer 04 Leverkusen',
    'RB Leipzig': 'RB Leipzig',
    'Union Berlin': '1. FC Union Berlin',
    'Freiburg': 'SC Freiburg',
    'Wolfsburg': 'VfL Wolfsburg',
    'Mainz': '1. FSV Mainz 05',
    'Borussia Mönchengladbach': 'Borussia Mönchengladbach',
    'Köln': '1. FC Köln',
    'Hoffenheim': 'TSG 1899 Hoffenheim',
    'Werder Bremen': 'Werder Bremen',
    'Eintracht Frankfurt': 'Eintracht Frankfurt',
    'Augsburg': 'FC Augsburg',
    'Stuttgart': 'VfB Stuttgart',
    'Bochum': 'VfL Bochum 1848',
    'Darmstadt': 'SV Darmstadt 98',
    'Heidenheim': '1. FC Heidenheim 1846',
    'St. Pauli': 'FC St. Pauli 1910',
    'Hamburg': 'Hamburger SV',
}


# ========== PAGE D'ACCUEIL ==========
def home(request):
    favorite = request.session.get('favorite_team')
    matches_to_display = []

    try:
        url = "https://api.football-data.org/v4/competitions/BL1/matches?limit=20"
        response = requests.get(url, headers=HEADERS, timeout=10)

        if response.status_code == 200:
            data = response.json()
            matches = data.get('matches', [])

            bundesliga_matches = [
                match for match in matches
                if match.get('competition', {}).get('code') == 'BL1'
            ]

            for match in bundesliga_matches[:15]:
                home_team_name = match.get('homeTeam', {}).get('name', '')
                away_team_name = match.get('awayTeam', {}).get('name', '')

                home_api_crest = match.get('homeTeam', {}).get('crest')
                away_api_crest = match.get('awayTeam', {}).get('crest')

                match['homeTeam']['logo'] = home_api_crest or get_team_logo(home_team_name)
                match['awayTeam']['logo'] = away_api_crest or get_team_logo(away_team_name)

                matches_to_display.append(match)

        else:
            messages.warning(
                request,
                f"Impossible de récupérer les matchs. Code erreur : {response.status_code}"
            )

    except requests.exceptions.RequestException as e:
        messages.error(request, f"Erreur de connexion API : {str(e)}")

    except Exception as e:
        messages.error(request, f"Erreur inattendue : {str(e)}")

    context = {
        'matches': matches_to_display,
        'teams': TEAMS,
        'favorite_team': favorite,
        'default_logo': DEFAULT_LOGO,
    }

    return render(request, 'core/home.html', context)


# ========== SÉLECTION D'ÉQUIPE ==========
@login_required
def select_team(request):
    if request.method == 'POST':
        team_name = request.POST.get('team_name')

        if team_name in TEAMS.values():
            request.session['favorite_team'] = team_name
            messages.success(
                request,
                f"{request.user.username}, tu supportes maintenant {team_name} !"
            )
        else:
            messages.warning(request, "Équipe non valide.")

    return redirect('home')


# ========== BUNDESLIGA WRAPPED ==========
def wrapped(request):
    favorite_team = request.session.get('favorite_team')

    if not favorite_team:
        messages.warning(request, "Sélectionnez d'abord votre équipe favorite !")
        return redirect('home')

    team_stats = {
        'wins': 0,
        'draws': 0,
        'losses': 0,
        'goals_for': 0,
        'goals_against': 0,
        'matches_played': 0,
    }

    context = {
        'favorite_team': favorite_team,
        'team_logo': get_team_logo(favorite_team),
        'stats': team_stats,
        'win_percentage': 0,
        'points': 0,
        'goal_difference': 0,
    }

    try:
        url_teams = "https://api.football-data.org/v4/competitions/BL1/teams"
        response = requests.get(url_teams, headers=HEADERS, timeout=10)

        team_id = None

        if response.status_code == 200:
            teams_data = response.json()
            all_teams = teams_data.get('teams', [])

            for team in all_teams:
                if team.get('name') == favorite_team or team.get('shortName') == favorite_team:
                    team_id = team.get('id')
                    context['team_logo'] = team.get('crest') or get_team_logo(favorite_team)
                    break

        if team_id:
            url_matches = f"https://api.football-data.org/v4/teams/{team_id}/matches?limit=50"
            matches_response = requests.get(url_matches, headers=HEADERS, timeout=10)

            if matches_response.status_code == 200:
                matches_data = matches_response.json()
                matches = matches_data.get('matches', [])

                for match in matches:
                    if match.get('status') != 'FINISHED':
                        continue

                    home_team = match.get('homeTeam', {}).get('name')
                    away_team = match.get('awayTeam', {}).get('name')

                    home_score = match.get('score', {}).get('fullTime', {}).get('home') or 0
                    away_score = match.get('score', {}).get('fullTime', {}).get('away') or 0

                    team_stats['matches_played'] += 1

                    if home_team == favorite_team:
                        team_stats['goals_for'] += home_score
                        team_stats['goals_against'] += away_score

                        if home_score > away_score:
                            team_stats['wins'] += 1
                        elif home_score == away_score:
                            team_stats['draws'] += 1
                        else:
                            team_stats['losses'] += 1

                    elif away_team == favorite_team:
                        team_stats['goals_for'] += away_score
                        team_stats['goals_against'] += home_score

                        if away_score > home_score:
                            team_stats['wins'] += 1
                        elif away_score == home_score:
                            team_stats['draws'] += 1
                        else:
                            team_stats['losses'] += 1

        if team_stats['matches_played'] > 0:
            win_percentage = round((team_stats['wins'] / team_stats['matches_played']) * 100)
            points = (team_stats['wins'] * 3) + team_stats['draws']
        else:
            win_percentage = 0
            points = 0

        goal_difference = team_stats['goals_for'] - team_stats['goals_against']

        if win_percentage >= 60:
            message = f"🔥 Exceptionnel ! {team_stats['wins']} victoires. Quelle saison !"
        elif win_percentage >= 40:
            message = f"👍 Solide ! {team_stats['wins']} victoires, une saison prometteuse."
        else:
            message = f"💪 Courage ! {team_stats['wins']} victoires à améliorer."

        context.update({
            'stats': team_stats,
            'win_percentage': win_percentage,
            'points': points,
            'goal_difference': goal_difference,
            'message': message,
        })

    except Exception as e:
        context['error'] = str(e)

    return render(request, 'core/wrapped.html', context)


# ========== RESET SESSION ==========
def reset_session(request):
    request.session.flush()
    messages.info(request, "Vos préférences ont été réinitialisées.")
    return redirect('home')