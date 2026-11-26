import nbformat as nbf

nb = nbf.v4.new_notebook()

cells = []

# --- Заглавие ---
cells.append(nbf.v4.new_markdown_cell(
"""# **Лабораторная работа 8: Графовая динамическая модель управления организацией (Театр)**

Данная работа посвящена моделированию организационной структуры театра как динамической графовой системы. 

В модели реализованы:
* Структурные уровни театра (руководство, творческий состав, производственные цеха, службы сцены, администрация)
* Механизм передачи задач и ресурсов во времени
* Сценарии поведения системы: штатный режим и форс-мажоры (болезнь ведущего актера, производственный сбой)
* Динамическая перестройка топологии графа при антикризисном управлении
* Статическая, интерактивная 3D и анимированная (GIF) визуализация всех сценариев"""
))

# --- Ячейка 1: Импорты ---
cells.append(nbf.v4.new_markdown_cell(
"""### **1. Импорт библиотек и настройка рабочего окружения**

Подключаем модули для работы с графами, численных расчетов, статической и интерактивной визуализации, а также сохранения анимаций."""
))

cells.append(nbf.v4.new_code_cell(
"""import os
import io
import copy
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from PIL import Image
from IPython.display import Image as IPyImage, display

# Цветовая палитра департаментов театра
DEPT_COLORS = {
    "Руководство": "#8A2BE2",       # Фиолетовый
    "Творчество": "#E67E22",        # Оранжево-терракотовый
    "Резерв": "#7F8C8D",            # Серый (резервный состав)
    "Цеха": "#2980B9",              # Синий
    "Службы сцены": "#27AE60",      # Зеленый
    "Администрация": "#D35400",     # Охра
    "Результат": "#F1C40F"          # Золото
}

# Цветовая палитра состояний узлов
STATUS_COLORS = {
    "IDLE": "#BDC3C7",              # Серый (ожидание)
    "WORKING": "#3498DB",           # Синий (в работе)
    "DONE": "#2ECC71",              # Зеленый (успешно завершено)
    "BLOCKED": "#E67E22",          # Оранжевый (заблокировано)
    "CRISIS": "#E74C3C",           # Красный (кризис / форс-мажор)
    "RECOVERING": "#9B59B6"        # Пурпурный (антикризисное восстановление)
}

print("Библиотеки успешно загружены.")"""
))

# --- Ячейка 2: Создание графа ---
cells.append(nbf.v4.new_markdown_cell(
"""### **2. Построение графовой модели театра**

Определяем узлы театра и связи между ними:
* **Руководство:** Худрук, Директор, Главный режиссер, Завпост
* **Творческий блок:** Режиссер-постановщик, Ведущий актер, Дублер премьера (резерв), Труппа
* **Производственные цеха:** Сценограф, Костюмерный цех, Бутафорский цех, Декорационный цех
* **Службы сцены:** Монтировочный цех, Осветительный цех, Звуковой цех, Помощник режиссера
* **Администрация и выпуск:** Маркетинг и PR, Билетная касса, Премьера

Связи делятся на управляющие, технологические (пайплайн) и резервные (активируются при сбоях)."""
))

cells.append(nbf.v4.new_code_cell(
"""def create_theatre_graph():
    G = nx.DiGraph()
    
    # 1. Руководство (Уровень 3)
    G.add_node("Худрук", dept="Руководство", layer=3, pos_2d=(1, 5), pos_3d=(1, 5, 3), total_work=15)
    G.add_node("Директор", dept="Руководство", layer=3, pos_2d=(4, 5), pos_3d=(4, 5, 3), total_work=15)
    G.add_node("Главный режиссер", dept="Руководство", layer=3, pos_2d=(0, 4), pos_3d=(0, 4, 2.5), total_work=18)
    G.add_node("Завпост", dept="Руководство", layer=3, pos_2d=(3.5, 4), pos_3d=(3.5, 4, 2.5), total_work=18)

    # 2. Творческий состав (Уровень 2)
    G.add_node("Режиссер-постановщик", dept="Творчество", layer=2, pos_2d=(-1, 3), pos_3d=(-1, 3, 2), total_work=20)
    G.add_node("Ведущий актер", dept="Творчество", layer=2, pos_2d=(-2, 1.8), pos_3d=(-2, 1.8, 1.5), total_work=22)
    G.add_node("Дублер премьера", dept="Резерв", layer=2, pos_2d=(-3.5, 1.2), pos_3d=(-3.5, 1.2, 1.5), total_work=20)
    G.add_node("Труппа (Ансамбль)", dept="Творчество", layer=2, pos_2d=(-1, 1.5), pos_3d=(-1, 1.5, 1.5), total_work=20)

    # 3. Производственные цеха (Уровень 1)
    G.add_node("Сценограф", dept="Цеха", layer=1, pos_2d=(1.5, 3), pos_3d=(1.5, 3, 2), total_work=16)
    G.add_node("Костюмерный цех", dept="Цеха", layer=1, pos_2d=(0.5, 2), pos_3d=(0.5, 2, 1), total_work=20)
    G.add_node("Бутафорский цех", dept="Цеха", layer=1, pos_2d=(2, 2), pos_3d=(2, 2, 1), total_work=18)
    G.add_node("Декорационный цех", dept="Цеха", layer=1, pos_2d=(3.5, 2), pos_3d=(3.5, 2, 1), total_work=22)

    # 4. Службы сцены (Уровень 0)
    G.add_node("Монтировочный цех", dept="Службы сцены", layer=0, pos_2d=(3, 0.5), pos_3d=(3, 0.5, 0.5), total_work=20)
    G.add_node("Осветительный цех", dept="Службы сцены", layer=0, pos_2d=(1.5, 0.5), pos_3d=(1.5, 0.5, 0.5), total_work=18)
    G.add_node("Звуковой цех", dept="Службы сцены", layer=0, pos_2d=(0, 0.5), pos_3d=(0, 0.5, 0.5), total_work=18)
    G.add_node("Помощник режиссера", dept="Службы сцены", layer=0, pos_2d=(-1.5, 0), pos_3d=(-1.5, 0, 0.5), total_work=25)

    # 5. Администрация и сбыт
    G.add_node("Маркетинг и PR", dept="Администрация", layer=1, pos_2d=(5, 3.5), pos_3d=(5, 3.5, 2), total_work=16)
    G.add_node("Билетная касса", dept="Администрация", layer=1, pos_2d=(5, 1.5), pos_3d=(5, 1.5, 1), total_work=20)
    G.add_node("Премьера (Спектакль)", dept="Результат", layer=0, pos_2d=(1.5, -1.5), pos_3d=(1.5, -1.5, 0), total_work=25)

    # Управляющие и технологические связи
    G.add_edge("Худрук", "Главный режиссер", type="command", active=True)
    G.add_edge("Директор", "Завпост", type="command", active=True)
    G.add_edge("Директор", "Маркетинг и PR", type="command", active=True)
    G.add_edge("Главный режиссер", "Режиссер-постановщик", type="command", active=True)
    
    G.add_edge("Завпост", "Декорационный цех", type="management", active=True)
    G.add_edge("Завпост", "Костюмерный цех", type="management", active=True)
    G.add_edge("Завпост", "Бутафорский цех", type="management", active=True)
    G.add_edge("Завпост", "Осветительный цех", type="management", active=True)
    G.add_edge("Завпост", "Звуковой цех", type="management", active=True)

    G.add_edge("Режиссер-постановщик", "Сценограф", type="task", active=True)
    G.add_edge("Режиссер-постановщик", "Ведущий актер", type="task", active=True)
    G.add_edge("Режиссер-постановщик", "Труппа (Ансамбль)", type="task", active=True)

    G.add_edge("Сценограф", "Декорационный цех", type="asset", active=True)
    G.add_edge("Сценограф", "Костюмерный цех", type="asset", active=True)
    G.add_edge("Сценограф", "Бутафорский цех", type="asset", active=True)

    G.add_edge("Костюмерный цех", "Ведущий актер", type="asset", active=True)
    G.add_edge("Костюмерный цех", "Труппа (Ансамбль)", type="asset", active=True)

    G.add_edge("Декорационный цех", "Монтировочный цех", type="asset", active=True)
    G.add_edge("Бутафорский цех", "Монтировочный цех", type="asset", active=True)

    G.add_edge("Монтировочный цех", "Помощник режиссера", type="sync", active=True)
    G.add_edge("Осветительный цех", "Помощник режиссера", type="sync", active=True)
    G.add_edge("Звуковой цех", "Помощник режиссера", type="sync", active=True)
    G.add_edge("Ведущий актер", "Помощник режиссера", type="sync", active=True)
    G.add_edge("Труппа (Ансамбль)", "Помощник режиссера", type="sync", active=True)

    G.add_edge("Маркетинг и PR", "Билетная касса", type="flow", active=True)
    G.add_edge("Билетная касса", "Премьера (Спектакль)", type="audience", active=True)
    G.add_edge("Помощник режиссера", "Премьера (Спектакль)", type="launch", active=True)

    # Резервные связи (активируются при форс-мажоре с актером)
    G.add_edge("Главный режиссер", "Дублер премьера", type="backup", active=False)
    G.add_edge("Костюмерный цех", "Дублер премьера", type="backup", active=False)
    G.add_edge("Дублер премьера", "Помощник режиссера", type="backup", active=False)

    return G

G = create_theatre_graph()
print(f"Граф театра сформирован: {G.number_of_nodes()} узлов, {G.number_of_edges()} связей.")"""
))

# --- Ячейка 3: Статическая визуализация ---
cells.append(nbf.v4.new_markdown_cell(
"""### **3. Статическая визуализация организационной структуры театра**

Построим граф на плоскости с цветовым разделением подразделений. Пунктирными стрелками выделены резервные антикризисные каналы."""
))

cells.append(nbf.v4.new_code_cell(
"""def plot_static_theatre_graph(G):
    pos = {n: G.nodes[n]["pos_2d"] for n in G.nodes}
    fig, ax = plt.subplots(figsize=(14, 9), dpi=110)
    ax.set_facecolor("#1A1A24")
    fig.patch.set_facecolor("#1A1A24")

    # Отрисовка связей
    for u, v, data in G.edges(data=True):
        p1 = pos[u]
        p2 = pos[v]
        is_backup = (data.get("type") == "backup")
        
        if is_backup:
            ax.annotate("", xy=p2, xytext=p1,
                        arrowprops=dict(arrowstyle="-|>", color="#95A5A6", lw=1.5, ls="--", shrinkA=18, shrinkB=18))
        else:
            ax.annotate("", xy=p2, xytext=p1,
                        arrowprops=dict(arrowstyle="-|>", color="#7F8C8D", lw=1.3, alpha=0.8, shrinkA=18, shrinkB=18))

    # Отрисовка узлов
    node_colors = [DEPT_COLORS[G.nodes[n]["dept"]] for n in G.nodes]
    xs = [pos[n][0] for n in G.nodes]
    ys = [pos[n][1] for n in G.nodes]
    ax.scatter(xs, ys, s=1100, c=node_colors, edgecolors="#FFFFFF", linewidths=1.8, zorder=5)

    # Подписи узлов
    for n in G.nodes:
        x, y = pos[n]
        dept = G.nodes[n]["dept"]
        ax.text(x, y - 0.26, f"{n}\\n({dept})", color="#FFFFFF", fontsize=8.5, fontweight="bold",
                ha="center", va="top", zorder=6,
                bbox=dict(boxstyle="round,pad=0.2", facecolor="#11111B", edgecolor="#444455", alpha=0.85))

    # Легенда департаментов
    legend_elements = [
        plt.Line2D([0], [0], marker='o', color='w', label=dept, markerfacecolor=col, markersize=10)
        for dept, col in DEPT_COLORS.items()
    ]
    legend_elements.append(plt.Line2D([0], [0], color='#95A5A6', lw=1.5, ls='--', label='Резервная связь'))
    
    ax.legend(handles=legend_elements, loc='upper right', facecolor='#222233', edgecolor='#444455', labelcolor='#FFFFFF')
    ax.set_title("Графовая модель театра: Структура подразделений и потоков задач", color="#00E5FF", fontsize=14, fontweight="bold", pad=15)
    ax.axis("off")
    plt.tight_layout()
    plt.show()

plot_static_theatre_graph(G)"""
))

# --- Ячейка 4: Интерактивная 3D визуализация Plotly ---
cells.append(nbf.v4.new_markdown_cell(
"""### **4. Интерактивная 3D-модель графовой структуры театра (Plotly)**

В 3D-представлении вертикальная ось Z отражает уровень иерархии управления (3: Руководство, 2: Творчество, 1: Производство, 0: Сцена и премьера). 

Граф можно свободно вращать мышью, масштабировать и изучать детальную информацию об узлах при наведении."""
))

cells.append(nbf.v4.new_code_cell(
"""def create_interactive_3d_theatre(G):
    node_x, node_y, node_z = [], [], []
    node_text, node_color = [], []
    
    for n in G.nodes:
        x, y, z = G.nodes[n]["pos_3d"]
        dept = G.nodes[n]["dept"]
        capacity = G.nodes[n].get("total_work", 20)
        
        node_x.append(x)
        node_y.append(y)
        node_z.append(z)
        node_color.append(DEPT_COLORS[dept])
        
        preds = list(G.predecessors(n))
        succs = list(G.successors(n))
        
        text = (f"<b>{n}</b><br>"
                f"Департамент: {dept}<br>"
                f"Уровень управления: {z}<br>"
                f"Трудоемкость: {capacity} ед.<br>"
                f"Входящие потоки: {', '.join(preds) if preds else 'источник'}<br>"
                f"Исходящие задачи: {', '.join(succs) if succs else 'финал'}")
        node_text.append(text)

    # Ребра
    edge_x, edge_y, edge_z = [], [], []
    for u, v in G.edges:
        p1 = G.nodes[u]["pos_3d"]
        p2 = G.nodes[v]["pos_3d"]
        edge_x.extend([p1[0], p2[0], None])
        edge_y.extend([p1[1], p2[1], None])
        edge_z.extend([p1[2], p2[2], None])

    edge_trace = go.Scatter3d(
        x=edge_x, y=edge_y, z=edge_z,
        mode='lines',
        line=dict(color='#8888AA', width=2),
        hoverinfo='none',
        name='Связи'
    )

    node_trace = go.Scatter3d(
        x=node_x, y=node_y, z=node_z,
        mode='markers+text',
        text=[n for n in G.nodes],
        textposition="top center",
        hoverinfo='text',
        hovertext=node_text,
        marker=dict(size=9, color=node_color, line=dict(color='#FFFFFF', width=1.5), opacity=0.95),
        name='Подразделения'
    )

    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        title="<b>Интерактивная 3D-модель структуры театра</b><br><sup>Вращайте и масштабируйте модель мышью</sup>",
        template="plotly_dark",
        scene=dict(
            xaxis=dict(showbackground=False, showticklabels=False, title=''),
            yaxis=dict(showbackground=False, showticklabels=False, title=''),
            zaxis=dict(showbackground=False, showticklabels=False, title='Уровни управления (Z)'),
            camera=dict(eye=dict(x=1.8, y=-1.8, z=1.5))
        ),
        margin=dict(l=0, r=0, b=0, t=60),
        height=650
    )
    return fig

fig_3d = create_interactive_3d_theatre(G)
fig_3d.write_html("theatre_3d_interactive.html")
fig_3d.show()"""
))

# --- Ячейка 5: Динамический симулятор ---
cells.append(nbf.v4.new_markdown_cell(
"""### **5. Программная реализация динамической модели и механизма форс-мажоров**

Динамическая модель функционирует пошагово (дискретное время $t = 0, 1, 2, \dots$):
* Каждый узел находится в одном из состояний: `IDLE` (ожидает входящих сигналов), `WORKING` (выполняет задачи), `DONE` (завершил работу), `BLOCKED` (заблокирован сбоем предшественника), `CRISIS` (отказ узла), `RECOVERING` (аварийное восстановление).
* При наступлении форс-мажора узел переходит в `CRISIS`. Это каскадно блокирует зависимые подразделения сцены.
* Антикризисное управление динамически модифицирует граф: деактивирует сбойное ребро, активирует резервные узлы и связи, увеличивает пропускную способность."""
))

cells.append(nbf.v4.new_code_cell(
"""class TheatreSimulator:
    def __init__(self, G, scenario="normal"):
        self.G = copy.deepcopy(G)
        self.scenario = scenario
        self.nodes = list(self.G.nodes)
        
        self.state = {}
        for n in self.nodes:
            self.state[n] = {
                "status": "IDLE",
                "progress": 0.0,
                "total_work": self.G.nodes[n].get("total_work", 20),
                "speed": 8.0,
                "stress": 0.0
            }
        
        # Руководство инициирует постановку на шаге 0
        self.state["Худрук"]["status"] = "WORKING"
        self.state["Директор"]["status"] = "WORKING"
        
        self.history = []
        self.step_num = 0

    def step(self):
        msg = f"Шаг {self.step_num}: "
        active_edges = []
        
        # 1. Логика форс-мажоров
        if self.scenario == "actor_illness":
            if self.step_num == 4:
                self.state["Ведущий актер"]["status"] = "CRISIS"
                msg += "[КРИЗИС] Заболел Ведущий актер! Репетиции под угрозой."
            elif self.step_num == 5:
                # Динамическая перестройка топологии графа
                self.G["Ведущий актер"]["Помощник режиссера"]["active"] = False
                self.G["Главный режиссер"]["Дублер премьера"]["active"] = True
                self.G["Костюмерный цех"]["Дублер премьера"]["active"] = True
                self.G["Дублер премьера"]["Помощник режиссера"]["active"] = True
                
                self.state["Дублер премьера"]["status"] = "RECOVERING"
                self.state["Дублер премьера"]["speed"] = 10.0 # форсированный темп
                msg += "[АНТИКРИЗИС] Ввод дублера премьера! Перемаршрутизация связей графа."
        
        elif self.scenario == "workshop_breakdown":
            if self.step_num == 3:
                self.state["Декорационный цех"]["status"] = "CRISIS"
                msg += "[КРИЗИС] Сбой в Декорационном цехе! Брак материалов."
            elif self.step_num == 5:
                # Антикризисное вмешательство руководства
                self.state["Декорационный цех"]["status"] = "RECOVERING"
                self.state["Декорационный цех"]["speed"] = 12.0
                self.state["Бутафорский цех"]["speed"] = 12.0
                msg += "[АНТИКРИЗИС] Завпост привлек внешних подрядчиков и мобилизовал бутафоров!"

        # 2. Выполнение задач работающими подразделениями
        for n in self.nodes:
            st = self.state[n]
            if st["status"] in ["WORKING", "RECOVERING"]:
                st["progress"] += st["speed"]
                st["stress"] = min(100.0, st["stress"] + 20.0)
                if st["progress"] >= st["total_work"]:
                    st["progress"] = st["total_work"]
                    st["status"] = "DONE"
                    st["stress"] = max(0.0, st["stress"] - 50.0)

        # 3. Передача импульсов готовности и обновление блокировок
        for n in self.nodes:
            st = self.state[n]
            if st["status"] in ["DONE", "CRISIS", "RECOVERING"]:
                continue
            
            active_preds = [p for p in self.G.predecessors(n) if self.G[p][n].get("active", True)]
            if not active_preds:
                continue
            
            # Проверка кризиса у предшественников
            crisis_preds = [p for p in active_preds if self.state[p]["status"] == "CRISIS"]
            if crisis_preds:
                st["status"] = "BLOCKED"
                continue
            
            if st["status"] == "BLOCKED" and not crisis_preds:
                st["status"] = "IDLE"

            # Переход в работу, если все предшественники завершили этап
            all_done = all(self.state[p]["status"] in ["DONE", "RECOVERING"] for p in active_preds)
            if all_done:
                st["status"] = "WORKING"
                for p in active_preds:
                    active_edges.append((p, n))

        snapshot = {
            "step": self.step_num,
            "states": copy.deepcopy(self.state),
            "active_edges": list(active_edges),
            "graph": copy.deepcopy(self.G),
            "message": msg
        }
        self.history.append(snapshot)
        self.step_num += 1
        return snapshot

    def run_all(self, total_steps=22):
        for _ in range(total_steps):
            self.step()

print("Класс симулятора TheatreSimulator готов к работе.")"""
))

# --- Ячейка 6: Генератор кадров и GIF ---
cells.append(nbf.v4.new_markdown_cell(
"""### **6. Функция генерации кадров и сборки анимированных GIF**

Каждый шаг симулятора визуализируется:
* Узлы подсвечиваются цветом текущего статуса (синий — работа, красный — кризис, фиолетовый — восстановление, зеленый — завершено)
* Активные ребра, по которым передаются задачи, подсвечиваются неоновым бирюзовым цветом
* Внизу отображается статус и процент выполнения каждого узла"""
))

cells.append(nbf.v4.new_code_cell(
"""def render_frame_to_image(snapshot, base_G, title=""):
    states = snapshot["states"]
    current_G = snapshot["graph"]
    step = snapshot["step"]
    msg = snapshot["message"]
    
    pos = {n: base_G.nodes[n]["pos_2d"] for n in base_G.nodes}
    
    fig, ax = plt.subplots(figsize=(14, 9), dpi=100)
    ax.set_facecolor("#1A1A24")
    fig.patch.set_facecolor("#1A1A24")
    
    # Ребра
    for u, v, data in current_G.edges(data=True):
        p1 = pos[u]
        p2 = pos[v]
        is_active = data.get("active", True)
        
        if not is_active:
            ax.annotate("", xy=p2, xytext=p1,
                        arrowprops=dict(arrowstyle="->", color="#444455", lw=1.2, ls="--", shrinkA=18, shrinkB=18))
        elif (u, v) in snapshot["active_edges"]:
            ax.annotate("", xy=p2, xytext=p1,
                        arrowprops=dict(arrowstyle="->", color="#00FFFF", lw=2.5, shrinkA=18, shrinkB=18))
        else:
            ax.annotate("", xy=p2, xytext=p1,
                        arrowprops=dict(arrowstyle="->", color="#666688", lw=1.2, alpha=0.7, shrinkA=18, shrinkB=18))
            
    # Узлы
    node_colors = [STATUS_COLORS[states[n]["status"]] for n in base_G.nodes]
    node_sizes = [1400 if states[n]["status"] in ["CRISIS", "WORKING", "RECOVERING"] else 1000 for n in base_G.nodes]
    
    xs = [pos[n][0] for n in base_G.nodes]
    ys = [pos[n][1] for n in base_G.nodes]
    ax.scatter(xs, ys, s=node_sizes, c=node_colors, edgecolors="#FFFFFF", linewidths=1.8, zorder=5)
    
    # Подписи
    for n in base_G.nodes:
        x, y = pos[n]
        st = states[n]
        status_label = st["status"]
        prog = int((st["progress"] / st["total_work"]) * 100)
        
        label_text = f"{n}\\n[{status_label} {prog}%]"
        ax.text(x, y - 0.28, label_text, color="#FFFFFF", fontsize=8, fontweight="bold",
                ha="center", va="top", zorder=6,
                bbox=dict(boxstyle="round,pad=0.2", facecolor="#11111B", edgecolor="#444455", alpha=0.85))
        
    ax.set_title(f"{title} | Шаг: {step}\\n{msg}", color="#00E5FF", fontsize=12, fontweight="bold", pad=15)
    ax.axis("off")
    plt.tight_layout()
    
    buf = io.BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf)

def generate_scenario_gif(scenario_name, filename, title, steps=22):
    G = create_theatre_graph()
    sim = TheatreSimulator(G, scenario=scenario_name)
    sim.run_all(steps)
    
    frames = []
    for snap in sim.history:
        img = render_frame_to_image(snap, G, title=title)
        frames.append(img)
        
    frames[0].save(filename, save_all=True, append_images=frames[1:], duration=650, loop=0)
    print(f"Анимация сохранена: {filename} ({len(frames)} кадров)")
    return sim"""
))

# --- Ячейка 7: Сценарий 1 (Штатный) ---
cells.append(nbf.v4.new_markdown_cell(
"""### **7. Моделирование сценария 1: Штатный процесс постановки спектакля**

В штатном режиме:
1. Задачи планомерно передаются от Худрука и Директора через режиссера и сценографа к цехам.
2. Цеха синхронно готовят костюмы, реквизит и декорации.
3. Ведущий актер и труппа репетируют, монтировщики готовят сцену.
4. Помощник режиссера сводит все элементы в генеральный прогон, и премьера завершается аншлагом."""
))

cells.append(nbf.v4.new_code_cell(
"""sim_normal = generate_scenario_gif("normal", "theatre_normal.gif", "Сценарий 1: Штатный процесс выпуска спектакля")
display(IPyImage(filename="theatre_normal.gif"))"""
))

# --- Ячейка 8: Сценарий 2 (Форс-мажор с актером) ---
cells.append(nbf.v4.new_markdown_cell(
"""### **8. Моделирование сценария 2 (Форс-мажор): Внезапная болезнь ведущего актера**

Развитие кризисной ситуации:
* На 4-м шаге `Ведущий актер` внезапно заболевает (`CRISIS`).
* Зависимый узел `Помощник режиссера` переходит в состояние `BLOCKED`, подготовка сцены и спектакля парализуется.
* **Антикризисное управление:** на 5-м шаге Главный режиссер инициирует экстренную реконфигурацию графа. Ребро к больному актеру отключается, активируются резервные связи к узлу `Дублер премьера`.
* Костюмерный цех форсированно подгоняет костюм, дублер входит в роль в ускоренном темпе (`RECOVERING`).
* После успешной подготовки дублера блокировка со сцены снимается, и спектакль выпускается вовремя!"""
))

cells.append(nbf.v4.new_code_cell(
"""sim_actor = generate_scenario_gif("actor_illness", "theatre_actor_crisis.gif", "Сценарий 2: Форс-мажор — Болезнь премьера и ввод дублера")
display(IPyImage(filename="theatre_actor_crisis.gif"))"""
))

# --- Ячейка 9: Сценарий 3 (Форс-мажор в цехах) ---
cells.append(nbf.v4.new_markdown_cell(
"""### **9. Моделирование сценария 3 (Форс-мажор): Срыв в производственном цехе**

Развитие производственного кризиса:
* На 3-м шаге в `Декорационном цехе` происходит авария станка и брак материалов (`CRISIS`).
* Задерживается сдача жестких декораций, монтировочный цех простаивает.
* **Антикризисное управление:** Завпост оперативно мобилизует мощности `Бутафорского цеха` и привлекает внешних подрядчиков (`RECOVERING`).
* Сверхурочная работа компенсирует отставание, и монтаж декораций на сцене завершается."""
))

cells.append(nbf.v4.new_code_cell(
"""sim_workshop = generate_scenario_gif("workshop_breakdown", "theatre_workshop_crisis.gif", "Сценарий 3: Форс-мажор — Авария в декорационном цехе и спасение графика")
display(IPyImage(filename="theatre_workshop_crisis.gif"))"""
))

# --- Ячейка 10: Сравнительный анализ графиков ---
cells.append(nbf.v4.new_markdown_cell(
"""### **10. Сравнительный анализ динамики и графики ключевых показателей**

Сравним поведение системы в трех сценариях:
1. Динамика готовности финального продукта (`Премьера`).
2. Количество узлов, находящихся в кризисе или блокировке на каждом шаге времени."""
))

cells.append(nbf.v4.new_code_cell(
"""fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5), dpi=100)
fig.patch.set_facecolor('#1E1E28')
ax1.set_facecolor('#14141E')
ax2.set_facecolor('#14141E')

steps = list(range(len(sim_normal.history)))

# 1. Прогресс премьеры
def get_premiere_progress(sim):
    return [snap["states"]["Премьера (Спектакль)"]["progress"] for snap in sim.history]

ax1.plot(steps, get_premiere_progress(sim_normal), marker='o', lw=2.5, color='#2ECC71', label='Штатный режим')
ax1.plot(steps, get_premiere_progress(sim_actor), marker='s', lw=2.5, color='#E74C3C', label='Форс-мажор: Актер')
ax1.plot(steps, get_premiere_progress(sim_workshop), marker='^', lw=2.5, color='#F39C12', label='Форс-мажор: Цех')

ax1.set_title("Готовность премьеры во времени", color="#FFFFFF", fontsize=12, fontweight="bold")
ax1.set_xlabel("Шаг симуляции (дни)", color="#FFFFFF")
ax1.set_ylabel("Выполненная работа (ед.)", color="#FFFFFF")
ax1.tick_params(colors='#FFFFFF')
ax1.grid(True, color='#333344', linestyle='--')
ax1.legend(facecolor='#222233', edgecolor='#444455', labelcolor='#FFFFFF')

# 2. Количество узлов в кризисе / блоке
def get_troubled_nodes(sim):
    return [sum(1 for s in snap["states"].values() if s["status"] in ["CRISIS", "BLOCKED"]) for snap in sim.history]

ax2.plot(steps, get_troubled_nodes(sim_normal), marker='o', lw=2.5, color='#2ECC71', label='Штатный режим')
ax2.plot(steps, get_troubled_nodes(sim_actor), marker='s', lw=2.5, color='#E74C3C', label='Форс-мажор: Актер')
ax2.plot(steps, get_troubled_nodes(sim_workshop), marker='^', lw=2.5, color='#F39C12', label='Форс-мажор: Цех')

ax2.set_title("Количество проблемных узлов (Crisis + Blocked)", color="#FFFFFF", fontsize=12, fontweight="bold")
ax2.set_xlabel("Шаг симуляции (дни)", color="#FFFFFF")
ax2.set_ylabel("Число узлов", color="#FFFFFF")
ax2.tick_params(colors='#FFFFFF')
ax2.grid(True, color='#333344', linestyle='--')
ax2.legend(facecolor='#222233', edgecolor='#444455', labelcolor='#FFFFFF')

plt.tight_layout()
plt.show()"""
))

# --- Ячейка 11: Выводы ---
cells.append(nbf.v4.new_markdown_cell(
"""### **11. Выводы по лабораторной работе**

В ходе выполнения лабораторной работы:
* Разработана структурная и динамическая графовая модель театральной организации, состоящая из 19 узлов и многослойных технологических зависимостей.
* Реализована симуляция дискретных шагов управления с передачей импульсов готовности между департаментами.
* Детально смоделированы сценарии форс-мажора (внезапная болезнь премьера и сбой в декорационном цехе), наглядно демонстрирующие распространение каскадных задержек.
* Показан алгоритм антикризисного управления через динамическую перемаршрутизацию графа (ввод дублера и перераспределение мощностей завпостом).
* Подготовлены статические диаграммы, интерактивная 3D-модель (Plotly) и GIF-анимации, наглядно отображающие эволюцию состояний узлов во времени.
* Модель полностью готова к экспорту и развертыванию в виде Web-прототипа на Flask."""
))

nb.cells = cells

with open("theatre_graph_model.ipynb", "w", encoding="utf-8") as f:
    nbf.write(nb, f)

print("theatre_graph_model.ipynb successfully created!")
