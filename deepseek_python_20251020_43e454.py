from flask import Flask, render_template, request, session, redirect, url_for, jsonify
import random
import json
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Измените на случайный ключ

class PlayerStats:
    def __init__(self, name):
        self.name = name
        self.games_played = 0
        self.total_invested = 0
        self.total_withdraw = 0
        self.total_profit = 0
        self.successful_games = 0

    def add_game(self, invested, withdraw=0):
        self.games_played += 1
        self.total_invested += invested
        self.total_withdraw += withdraw
        self.total_profit = self.total_withdraw - self.total_invested
        if withdraw > 0:
            self.successful_games += 1

    def get_success_rate(self):
        return (self.successful_games / self.games_played * 100) if self.games_played > 0 else 0

    def to_dict(self):
        return {
            'name': self.name,
            'games_played': self.games_played,
            'total_invested': self.total_invested,
            'total_withdraw': self.total_withdraw,
            'total_profit': self.total_profit,
            'successful_games': self.successful_games,
            'success_rate': self.get_success_rate()
        }

class SiteStats:
    def __init__(self, name):
        self.name = name
        self.games_played = 0
        self.total_invested = 0
        self.total_withdraw = 0
        self.total_profit = 0
        self.successful_games = 0

    def add_game(self, invested, withdraw=0):
        self.games_played += 1
        self.total_invested += invested
        self.total_withdraw += withdraw
        self.total_profit = self.total_withdraw - self.total_invested
        if withdraw > 0:
            self.successful_games += 1

    def get_success_rate(self):
        return (self.successful_games / self.games_played * 100) if self.games_played > 0 else 0

    def get_roi(self):
        return (self.total_profit / self.total_invested * 100) if self.total_invested > 0 else 0

    def to_dict(self):
        return {
            'name': self.name,
            'games_played': self.games_played,
            'total_invested': self.total_invested,
            'total_withdraw': self.total_withdraw,
            'total_profit': self.total_profit,
            'successful_games': self.successful_games,
            'success_rate': self.get_success_rate(),
            'roi': self.get_roi()
        }

class PovertyGame:
    def __init__(self):
        self.players = ["Олег", "Гоша", "Дворников", "Алкоголик Саша"]
        self.amounts = [50, 100, 200, 100, 200, 100, 200, 300, 400, 500]
        self.sites = [
            "case-battle.life", "topskin.vip", "leetcase.skin", "skinhouse.gg",
            "cs2drop.net", "cs2case.io", "dinodrop.io", "casehunt.cc",
            "skinbro.net", "ggdrop.red", "mycsgo.club", "forcedrop.vip"
        ]
        
    def init_session(self):
        """Инициализация сессии"""
        if 'history' not in session:
            session['history'] = []
        if 'player_stats' not in session:
            session['player_stats'] = {player: PlayerStats(player).to_dict() for player in self.players}
        if 'site_stats' not in session:
            session['site_stats'] = {site: SiteStats(site).to_dict() for site in self.sites}
        if 'total_games' not in session:
            session['total_games'] = 0

    def save_game_result(self, player, site, amount, withdraw=0):
        """Сохранение результата игры"""
        game_data = {
            'player': player,
            'site': site,
            'amount': amount,
            'withdraw': withdraw,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'profit': withdraw - amount
        }
        
        # Обновляем историю
        history = session['history']
        history.append(game_data)
        session['history'] = history[-20:]  # Храним только последние 20 игр
        
        # Обновляем статистику игрока
        player_stats = session['player_stats']
        if player in player_stats:
            stats = player_stats[player]
            stats['games_played'] += 1
            stats['total_invested'] += amount
            stats['total_withdraw'] += withdraw
            stats['total_profit'] = stats['total_withdraw'] - stats['total_invested']
            if withdraw > 0:
                stats['successful_games'] += 1
            stats['success_rate'] = (stats['successful_games'] / stats['games_played'] * 100) if stats['games_played'] > 0 else 0
            player_stats[player] = stats
        
        # Обновляем статистику сайта
        site_stats = session['site_stats']
        if site in site_stats:
            stats = site_stats[site]
            stats['games_played'] += 1
            stats['total_invested'] += amount
            stats['total_withdraw'] += withdraw
            stats['total_profit'] = stats['total_withdraw'] - stats['total_invested']
            if withdraw > 0:
                stats['successful_games'] += 1
            stats['success_rate'] = (stats['successful_games'] / stats['games_played'] * 100) if stats['games_played'] > 0 else 0
            stats['roi'] = (stats['total_profit'] / stats['total_invested'] * 100) if stats['total_invested'] > 0 else 0
            site_stats[site] = stats
        
        session['total_games'] += 1
        session.modified = True

    def get_overall_stats(self):
        """Получение общей статистики"""
        history = session.get('history', [])
        if not history:
            return {
                'total_games': 0,
                'total_invested': 0,
                'total_withdraw': 0,
                'total_profit': 0,
                'successful_games': 0,
                'success_rate': 0
            }
        
        total_invested = sum(game['amount'] for game in history)
        total_withdraw = sum(game['withdraw'] for game in history)
        total_profit = total_withdraw - total_invested
        successful_games = sum(1 for game in history if game['withdraw'] > 0)
        success_rate = (successful_games / len(history)) * 100
        
        return {
            'total_games': len(history),
            'total_invested': total_invested,
            'total_withdraw': total_withdraw,
            'total_profit': total_profit,
            'successful_games': successful_games,
            'success_rate': success_rate
        }

game = PovertyGame()

@app.route('/')
def index():
    """Главная страница"""
    game.init_session()
    return render_template('index.html')

@app.route('/player_selection')
def player_selection():
    """Выбор игрока"""
    game.init_session()
    return render_template('player_selection.html', 
                         players=game.players, 
                         player_stats=session['player_stats'])

@app.route('/deposit/<player>')
def deposit(player):
    """Ввод депозита"""
    game.init_session()
    if player not in game.players:
        return redirect(url_for('player_selection'))
    
    return render_template('deposit.html', 
                         player=player, 
                         player_stats=session['player_stats'][player])

@app.route('/site_selection', methods=['POST'])
def site_selection():
    """Выбор сайта"""
    game.init_session()
    player = request.form.get('player')
    amount = int(request.form.get('amount'))
    
    if not player or not amount:
        return redirect(url_for('player_selection'))
    
    session['current_game'] = {
        'player': player,
        'amount': amount
    }
    
    return render_template('site_selection.html',
                         player=player,
                         amount=amount,
                         sites=game.sites,
                         site_stats=session['site_stats'])

@app.route('/withdraw/<int:site_index>')
def withdraw(site_index):
    """Ввод суммы вывода"""
    game.init_session()
    current_game = session.get('current_game')
    if not current_game or site_index >= len(game.sites):
        return redirect(url_for('player_selection'))
    
    site = game.sites[site_index]
    current_game['site'] = site
    session['current_game'] = current_game
    
    return render_template('withdraw.html',
                         player=current_game['player'],
                         site=site,
                         amount=current_game['amount'])

@app.route('/result', methods=['POST'])
def result():
    """Отображение результата"""
    game.init_session()
    current_game = session.get('current_game')
    if not current_game:
        return redirect(url_for('player_selection'))
    
    try:
        withdraw_amount = int(request.form.get('withdraw_amount', 0))
    except ValueError:
        withdraw_amount = 0
    
    # Сохраняем результат игры
    game.save_game_result(
        current_game['player'],
        current_game['site'],
        current_game['amount'],
        withdraw_amount
    )
    
    profit = withdraw_amount - current_game['amount']
    
    return render_template('result.html',
                         player=current_game['player'],
                         site=current_game['site'],
                         amount=current_game['amount'],
                         withdraw=withdraw_amount,
                         profit=profit,
                         player_stats=session['player_stats'][current_game['player']])

@app.route('/history')
def history():
    """История игр"""
    game.init_session()
    return render_template('history.html', history=session['history'])

@app.route('/stats')
def stats():
    """Общая статистика"""
    game.init_session()
    overall_stats = game.get_overall_stats()
    return render_template('stats.html', stats=overall_stats)

@app.route('/player_stats')
def player_stats():
    """Статистика игроков"""
    game.init_session()
    return render_template('player_stats.html', 
                         players=game.players,
                         player_stats=session['player_stats'])

@app.route('/site_rating')
def site_rating():
    """Рейтинг сайтов"""
    game.init_session()
    site_stats = session['site_stats']
    
    # Сортируем сайты по ROI
    sorted_sites = sorted(
        [(site, stats) for site, stats in site_stats.items() if stats['games_played'] > 0],
        key=lambda x: x[1]['roi'],
        reverse=True
    )
    
    return render_template('site_rating.html', sorted_sites=sorted_sites)

@app.route('/reset')
def reset():
    """Сброс статистики"""
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)