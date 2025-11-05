from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime
import json

app = Flask(__name__)

# Store reminders in memory (will reset when server restarts)
reminders_data = []
next_id = 1

# ---------- CLEAN EXPIRED REMINDERS ----------
def clean_expired_reminders():
    global reminders_data
    now = datetime.now()
    current_date = now.strftime("%Y-%m-%d")
    current_time = now.strftime("%H:%M")
    
    # Remove reminders where date has passed OR (date is today AND time has passed)
    reminders_data = [
        r for r in reminders_data 
        if not (r['date'] < current_date or 
                (r['date'] == current_date and r['time'] < current_time))
    ]

# ---------- GET ALL REMINDERS ----------
def get_reminders():
    clean_expired_reminders()
    return reminders_data

@app.route('/')
def index():
    reminders = get_reminders()
    week_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    week_data = {day: [] for day in week_days}
    
    for r in reminders:
        week_data[r['day_of_week']].append({
            'id': r['id'], 
            'title': r['title'], 
            'date': r['date'], 
            'time': r['time']
        })
    
    return render_template("index.html", week_data=week_data)

@app.route('/add', methods=['POST'])
def add():
    global next_id
    
    title = request.form.get('title')
    date = request.form.get('date')
    time = request.form.get('time')
    
    if title and date and time:
        dt = datetime.strptime(date, "%Y-%m-%d")
        day_of_week = dt.strftime("%A")
        
        reminder = {
            'id': next_id,
            'title': title,
            'date': date,
            'time': time,
            'day_of_week': day_of_week
        }
        
        reminders_data.append(reminder)
        next_id += 1
    
    return redirect(url_for('index'))

@app.route('/delete/<int:rem_id>')
def delete(rem_id):
    global reminders_data
    reminders_data = [r for r in reminders_data if r['id'] != rem_id]
    return redirect(url_for('index'))

# API endpoint to check for expired reminders (optional - for auto-refresh)
@app.route('/api/reminders')
def api_reminders():
    reminders = get_reminders()
    week_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    week_data = {day: [] for day in week_days}
    
    for r in reminders:
        week_data[r['day_of_week']].append({
            'id': r['id'], 
            'title': r['title'], 
            'date': r['date'], 
            'time': r['time']
        })
    
    return jsonify(week_data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)


