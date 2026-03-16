from flask import Flask, request, render_template_string
import csv
import os
import json

app = Flask(__name__)

TRANSLATIONS = {
    'ru': {
        'nav_archive': 'Архив задач', 'nav_info': 'Аналитика и Миссия',
        'title': 'ApexMath Archive', 'diff': 'Сложность', 'year': 'Годы', 
        'branch': 'Раздел', 'tags': 'Теги', 'search_btn': 'Найти',
        'all_branches': 'Все разделы', 'alg': 'Алгебра', 'geom': 'Геометрия', 
        'nt': 'Теория чисел', 'comb': 'Комбинаторика', 'class': 'кл.',
        'not_found': 'Задач не найдено.', 'stats_title': 'Статистика базы',
        'chart_topics': 'Количество задач по темам',
        'chart_diff': 'Средняя сложность разделов',
        'mission_title': 'Зачем это нужно?',
        'mission_text': 'Вспомните, сколько раз при подготовке к олимпиадам вы не могли найти задачи именно под свой уровень? Либо слишком просто, либо сразу межнар. Матол огромен, но он — хаос. Этот проект создан, чтобы структурировать этот хаос и дать каждому олимпиаднику инструмент для точечной прокачки своих слабых мест.'
    },
    'en': {
        'nav_archive': 'Archive', 'nav_info': 'Analytics',
        'title': 'ApexMath Archive', 'diff': 'Difficulty', 'year': 'Years', 
        'branch': 'Branch', 'tags': 'Tags', 'search_btn': 'Search',
        'all_branches': 'All Branches', 'alg': 'Algebra', 'geom': 'Geometry', 
        'nt': 'Number Theory', 'comb': 'Combinatorics', 'class': 'grade',
        'not_found': 'No problems found.', 'stats_title': 'Data Analysis',
        'chart_topics': 'Problems per Topic',
        'chart_diff': 'Avg Difficulty per Branch',
        'mission_title': 'Our Purpose',
        'mission_text': 'Remember the struggle of finding problems exactly for your level? Matol is a treasure, but it is chaotic. This project brings order to that chaos, allowing targeted practice for every math athlete.'
    }
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="{{ lang }}">
<head>
    <meta charset="utf-8">
    <title>{{ t.title }}</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script>
        window.MathJax = { tex: { inlineMath: [['$', '$'], ['\\\\(', '\\\\)']], processEscapes: true } };
    </script>
    <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
    <style>
        :root {
            --bg: #0b1120; --panel: #1e293b; --accent: #10b981;
            --text: #f8fafc; --text-dim: #94a3b8;
            --easy: #10b981; --medium: #facc15; --hard: #ef4444;
        }
        body { font-family: 'Inter', sans-serif; background: var(--bg); color: var(--text); margin: 0; padding: 0; }
        nav { background: var(--panel); padding: 15px 0; border-bottom: 1px solid rgba(255,255,255,0.05); position: sticky; top: 0; z-index: 1000; backdrop-filter: blur(10px); }
        .nav-container { max-width: 1000px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; padding: 0 20px; }
        .nav-links { display: flex; gap: 25px; }
        .nav-links a { color: var(--text-dim); text-decoration: none; font-weight: 600; font-size: 0.85em; text-transform: uppercase; transition: 0.3s; }
        .nav-links a.active { color: var(--accent); border-bottom: 2px solid var(--accent); padding-bottom: 5px; }
        
        .container { max-width: 1000px; margin: 40px auto; padding: 0 20px; }
        .l-btn { cursor: pointer; padding: 4px 12px; border-radius: 20px; border: 1px solid #334155; font-size: 0.8em; text-decoration: none; color: var(--text-dim); }
        .l-btn.active { background: var(--accent); color: white; }

        h1 { text-align: center; font-size: 3em; font-weight: 800; background: linear-gradient(90deg, #10b981, #3b82f6); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }

        /* ИНФО ВКЛАДКА */
        .dashboard-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 25px; margin-top: 30px; }
        .chart-box { background: var(--panel); padding: 25px; border-radius: 20px; border: 1px solid rgba(255,255,255,0.05); }
        .mission-box { background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); padding: 40px; border-radius: 24px; margin-bottom: 30px; border-left: 8px solid var(--accent); }
        .mission-text { font-size: 1.25em; line-height: 1.7; color: #e2e8f0; font-style: italic; }

        /* АРХИВ */
        .filters { background: var(--panel); padding: 30px; border-radius: 20px; margin-bottom: 30px; }
        .f-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 25px; }
        label { display: block; margin-bottom: 10px; font-size: 0.8em; color: var(--text-dim); text-transform: uppercase; font-weight: 800; }
        select, input[type="text"] { width: 100%; padding: 14px; background: #0f172a; border: 1px solid #334155; color: white; border-radius: 12px; box-sizing: border-box; }

        .slider-wrap { margin-bottom: 30px; }
        .range-cont { position: relative; height: 6px; background: #334155; border-radius: 3px; }
        .range-bar { position: absolute; height: 100%; background: var(--accent); border-radius: 3px; }
        input[type="range"] { position: absolute; width: 100%; top: -6px; -webkit-appearance: none; background: none; pointer-events: none; }
        input[type="range"]::-webkit-slider-thumb { -webkit-appearance: none; width: 18px; height: 18px; border-radius: 50%; background: white; border: 3px solid var(--accent); cursor: pointer; pointer-events: all; position: relative; }

        .task-card { background: var(--panel); padding: 20px; border-radius: 15px; margin-bottom: 12px; cursor: pointer; display: flex; justify-content: space-between; align-items: center; transition: 0.3s; }
        .task-card:hover { transform: translateY(-3px); background: #263349; }
        .card-diff { padding: 6px 14px; border-radius: 10px; font-weight: 800; }
        .diff-easy { color: var(--easy); background: rgba(16, 185, 129, 0.1); }
        .diff-medium { color: var(--medium); background: rgba(250, 204, 21, 0.1); }
        .diff-hard { color: var(--hard); background: rgba(239, 68, 68, 0.1); }

        .modal { display: none; position: fixed; z-index: 2000; left: 0; top: 0; width: 100%; height: 100%; background: rgba(0,0,0,0.9); backdrop-filter: blur(10px); }
        .modal-content { background: var(--panel); margin: 5% auto; padding: 50px; border-radius: 30px; max-width: 750px; position: relative; border: 1px solid rgba(255,255,255,0.1); }
        .close { position: absolute; right: 25px; top: 20px; color: var(--text-dim); font-size: 35px; cursor: pointer; }
    </style>
</head>
<body>
    <nav>
        <div class="nav-container">
            <div class="nav-links">
                <a href="/?view=archive&lang={{ lang }}" class="{% if view == 'archive' %}active{% endif %}">{{ t.nav_archive }}</a>
                <a href="/?view=info&lang={{ lang }}" class="{% if view == 'info' %}active{% endif %}">{{ t.nav_info }}</a>
            </div>
            <div class="lang-switcher">
                <a class="l-btn {% if lang == 'ru' %}active{% endif %}" href="/?view={{ view }}&lang=ru">RU</a>
                <a class="l-btn {% if lang == 'en' %}active{% endif %}" href="/?view={{ view }}&lang=en">EN</a>
            </div>
        </div>
    </nav>

    <div class="container">
        <h1>{{ t.title }}</h1>

        {% if view == 'info' %}
        <div class="mission-box">
            <label>{{ t.mission_title }}</label>
            <p class="mission-text">«{{ t.mission_text }}»</p>
        </div>

        <div class="dashboard-grid">
            <div class="chart-box">
                <label>{{ t.chart_topics }}</label>
                <canvas id="topicChart"></canvas>
            </div>
            <div class="chart-box">
                <label>{{ t.chart_diff }}</label>
                <canvas id="diffChart"></canvas>
            </div>
        </div>

        <script>
            const topicLabels = {{ stats.labels | tojson }};
            const topicData = {{ stats.counts | tojson }};
            const diffData = {{ stats.avg_diff | tojson }};

            new Chart(document.getElementById('topicChart'), {
                type: 'bar',
                data: {
                    labels: topicLabels,
                    datasets: [{
                        label: 'Задач',
                        data: topicData,
                        backgroundColor: '#10b981',
                        borderRadius: 8
                    }]
                },
                options: { plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, grid: { color: '#334155' } } } }
            });

            new Chart(document.getElementById('diffChart'), {
                type: 'bar',
                data: {
                    labels: topicLabels,
                    datasets: [{
                        label: 'Средняя сложность',
                        data: diffData,
                        backgroundColor: '#3b82f6',
                        borderRadius: 8
                    }]
                },
                options: { plugins: { legend: { display: false } }, scales: { y: { min: 1, max: 20, grid: { color: '#334155' } } } }
            });
        </script>

        {% else %}
        <form method="GET" class="filters">
            <input type="hidden" name="lang" value="{{ lang }}"><input type="hidden" name="view" value="archive">
            <div class="f-grid">
                <div><label>{{ t.branch }}</label>
                <select name="topic">
                    <option value="">{{ t.all_branches }}</option>
                    <option value="Алгебра" {% if selected_topic == 'Алгебра' %}selected{% endif %}>{{ t.alg }}</option>
                    <option value="Геометрия" {% if selected_topic == 'Геометрия' %}selected{% endif %}>{{ t.geom }}</option>
                    <option value="Теория чисел" {% if selected_topic == 'Теория чисел' %}selected{% endif %}>{{ t.nt }}</option>
                    <option value="Комбинаторика" {% if selected_topic == 'Комбинаторика' %}selected{% endif %}>{{ t.comb }}</option>
                </select></div>
                <div><label>{{ t.tags }}</label><input type="text" name="tags" value="{{ tags }}"></div>
            </div>
            <div class="slider-wrap">
                <label>{{ t.diff }}: {{ min_diff }} - {{ max_diff }}</label>
                <div class="range-cont">
                    <div id="diff-bar" class="range-bar"></div>
                    <input type="range" name="min_diff" id="min-diff" min="1" max="20" value="{{ min_diff }}" oninput="updateRange('diff', 1, 20)">
                    <input type="range" name="max_diff" id="max-diff" min="1" max="20" value="{{ max_diff }}" oninput="updateRange('diff', 1, 20)">
                </div>
            </div>
            <button type="submit" class="main-btn">{{ t.search_btn }}</button>
        </form>

        <div class="results">
            {% for p in problems %}
                <div class="task-card" onclick="openModal('{{ p.id }}')">
                    <div class="card-info"><b>{{ p.topic }}</b> | {{ p.stage }} &bull; {{ p.year }}</div>
                    {% set d = p.difficulty | int %}
                    <div class="card-diff {% if d <= 7 %}diff-easy{% elif d <= 14 %}diff-medium{% else %}diff-hard{% endif %}">{{ p.difficulty }}</div>
                    <div id="text-{{ p.id }}" style="display:none;">{{ p.condition }}</div>
                </div>
            {% endfor %}
        </div>
        {% endif %}
    </div>

    <div id="myModal" class="modal"><div class="modal-content"><span class="close" onclick="closeModal()">&times;</span><div id="modal-body"></div></div></div>

    <script>
        function updateRange(id, min, max) {
            let i1 = document.getElementById('min-' + id), i2 = document.getElementById('max-' + id);
            let bar = document.getElementById(id + '-bar');
            let v1 = parseInt(i1.value), v2 = parseInt(i2.value);
            if (v1 > v2) [v1, v2] = [v2, v1];
            let p1 = ((v1 - min) / (max - min)) * 100, p2 = ((v2 - min) / (max - min)) * 100;
            bar.style.left = p1 + "%"; bar.style.width = (p2 - p1) + "%";
        }
        function openModal(id) {
            document.getElementById('modal-body').innerHTML = document.getElementById('text-' + id).innerHTML;
            document.getElementById('myModal').style.display = "block";
            if (window.MathJax) MathJax.typesetPromise();
        }
        function closeModal() { document.getElementById('myModal').style.display = "none"; }
        window.onload = function() { if(document.getElementById('min-diff')) updateRange('diff', 1, 20); }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    lang = request.args.get('lang', 'ru')
    view = request.args.get('view', 'archive')
    t = TRANSLATIONS.get(lang, TRANSLATIONS['ru'])
    
    all_p = []
    if os.path.exists('problems.csv'):
        with open('problems.csv', encoding='utf-8') as f:
            all_p = list(csv.DictReader(f))

    # --- ЖЕСТКИЙ АНАЛИЗ ДАННЫХ (Python Side) ---
    topics = ["Алгебра", "Геометрия", "Теория чисел", "Комбинаторика"]
    counts = []
    avg_diffs = []
    
    for top in topics:
        tasks = [p for p in all_p if p['topic'] == top]
        counts.append(len(tasks))
        if tasks:
            avg = sum(int(p['difficulty']) for p in tasks) / len(tasks)
            avg_diffs.append(round(avg, 1))
        else:
            avg_diffs.append(0)

    stats = {"labels": topics, "counts": counts, "avg_diff": avg_diffs}

    # --- ФИЛЬТРАЦИЯ ---
    min_diff = int(request.args.get('min_diff', 1))
    max_diff = int(request.args.get('max_diff', 20))
    selected_topic = request.args.get('topic', '')
    tags = request.args.get('tags', '').lower()
    
    filtered = []
    d1, d2 = sorted([min_diff, max_diff])
    for p in all_p:
        try:
            if selected_topic and p['topic'] != selected_topic: continue
            if tags and tags not in p.get('tags', '').lower(): continue
            d = int(p['difficulty'])
            if d1 <= d <= d2: filtered.append(p)
        except: continue

    return render_template_string(
        HTML_TEMPLATE, t=t, lang=lang, view=view, problems=filtered, stats=stats,
        selected_topic=selected_topic, tags=tags, min_diff=d1, max_diff=d2
    )

if __name__ == '__main__':
    app.run(port=5001, debug=True)