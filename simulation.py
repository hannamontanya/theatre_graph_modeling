import copy
import networkx as nx

DEPT_COLORS = {
    "Руководство": "#8A2BE2",       # Фиолетовый
    "Творчество": "#E67E22",        # Оранжево-терракотовый
    "Резерв": "#7F8C8D",            # Серый (резерв)
    "Цеха": "#2980B9",              # Синий
    "Службы сцены": "#27AE60",      # Зеленый
    "Администрация": "#D35400",     # Охра
    "Результат": "#F1C40F"          # Золото
}

STATUS_COLORS = {
    "IDLE": "#95A5A6",              # Серый
    "WORKING": "#3498DB",           # Синий (в работе)
    "DONE": "#2ECC71",              # Зеленый (завершено)
    "BLOCKED": "#E67E22",          # Оранжевый (заблокировано)
    "CRISIS": "#E74C3C",           # Красный (кризис)
    "RECOVERING": "#9B59B6"        # Пурпурный (восстановление)
}

def create_theatre_graph():
    G = nx.DiGraph()
    
    # 1. Руководство
    G.add_node("Худрук", dept="Руководство", layer=3, pos_x=200, pos_y=-300, total_work=15)
    G.add_node("Директор", dept="Руководство", layer=3, pos_x=500, pos_y=-300, total_work=15)
    G.add_node("Главный режиссер", dept="Руководство", layer=3, pos_x=50, pos_y=-180, total_work=18)
    G.add_node("Завпост", dept="Руководство", layer=3, pos_x=450, pos_y=-180, total_work=18)

    # 2. Творческий состав
    G.add_node("Режиссер-постановщик", dept="Творчество", layer=2, pos_x=-100, pos_y=-60, total_work=20)
    G.add_node("Ведущий актер", dept="Творчество", layer=2, pos_x=-250, pos_y=60, total_work=22)
    G.add_node("Дублер премьера", dept="Резерв", layer=2, pos_x=-420, pos_y=60, total_work=20)
    G.add_node("Труппа (Ансамбль)", dept="Творчество", layer=2, pos_x=-100, pos_y=60, total_work=20)

    # 3. Производственные цеха
    G.add_node("Сценограф", dept="Цеха", layer=1, pos_x=150, pos_y=-60, total_work=16)
    G.add_node("Костюмерный цех", dept="Цеха", layer=1, pos_x=80, pos_y=60, total_work=20)
    G.add_node("Бутафорский цех", dept="Цеха", layer=1, pos_x=260, pos_y=60, total_work=18)
    G.add_node("Декорационный цех", dept="Цеха", layer=1, pos_x=440, pos_y=60, total_work=22)

    # 4. Службы сцены
    G.add_node("Монтировочный цех", dept="Службы сцены", layer=0, pos_x=350, pos_y=200, total_work=20)
    G.add_node("Осветительный цех", dept="Службы сцены", layer=0, pos_x=180, pos_y=200, total_work=18)
    G.add_node("Звуковой цех", dept="Службы сцены", layer=0, pos_x=20, pos_y=200, total_work=18)
    G.add_node("Помощник режиссера", dept="Службы сцены", layer=0, pos_x=-160, pos_y=220, total_work=25)

    # 5. Администрация и сбыт
    G.add_node("Маркетинг и PR", dept="Администрация", layer=1, pos_x=650, pos_y=-60, total_work=16)
    G.add_node("Билетная касса", dept="Администрация", layer=1, pos_x=650, pos_y=120, total_work=20)
    G.add_node("Премьера (Спектакль)", dept="Результат", layer=0, pos_x=200, pos_y=360, total_work=25)

    # Связи управления и координации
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

class TheatreSimulator:
    def __init__(self, scenario="normal"):
        self.base_G = create_theatre_graph()
        self.G = copy.deepcopy(self.base_G)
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
        
        self.state["Худрук"]["status"] = "WORKING"
        self.state["Директор"]["status"] = "WORKING"
        
        self.history = []
        self.logs = []
        self.step_num = 0
        self.crisis_active = {} # тип кризиса -> шаг возникновения
        self.logs.append({
            "step": 0,
            "type": "info",
            "text": "Старт сезона: Худрук утверждает пьесу, Директор открывает финансирование постановки."
        })
        self.logs.append({
            "step": 0,
            "type": "info",
            "text": "Руководство (Худрук и Директор) приступило к разработке концепции спектакля."
        })

    def step(self):
        self.step_num += 1
        active_edges = []
        
        # 1. Автоматический запуск сценариев по расписанию
        if self.scenario == "actor_illness" and self.step_num == 4:
            self.trigger_crisis("actor")
        elif self.scenario == "workshop_breakdown" and self.step_num == 3:
            self.trigger_crisis("workshop")

        # 2. Адаптивное антикризисное управление (Self-healing система):
        # Руководство реагирует уже на следующем шаге
        for c_type, triggered_step in list(self.crisis_active.items()):
            if self.step_num >= triggered_step + 1:
                self.resolve_crisis(c_type)

        # 2. Выполнение работ активными подразделениями
        just_finished = []
        for n in self.nodes:
            st = self.state[n]
            if st["status"] in ["WORKING", "RECOVERING"]:
                st["progress"] += st["speed"]
                st["stress"] = min(100.0, st["stress"] + 20.0)
                if st["progress"] >= st["total_work"]:
                    st["progress"] = st["total_work"]
                    st["status"] = "DONE"
                    st["stress"] = max(0.0, st["stress"] - 50.0)
                    just_finished.append(n)
                    self.logs.append({
                        "step": self.step_num,
                        "type": "success",
                        "text": f"Подразделение '{n}' успешно завершило свой этап (готовность 100%)."
                    })

        # 3. Передача задач и активация зависимых подразделений
        for n in self.nodes:
            st = self.state[n]
            if st["status"] in ["DONE", "CRISIS", "RECOVERING"]:
                continue
            
            active_preds = [p for p in self.G.predecessors(n) if self.G[p][n].get("active", True)]
            if not active_preds:
                continue
            
            crisis_preds = [p for p in active_preds if self.state[p]["status"] == "CRISIS"]
            if crisis_preds:
                if st["status"] != "BLOCKED":
                    self.logs.append({
                        "step": self.step_num,
                        "type": "warning",
                        "text": f"Подразделение '{n}' заблокировано: ожидание восстановления '{crisis_preds[0]}'."
                    })
                st["status"] = "BLOCKED"
                continue
            
            # Если узел был заблокирован, но помеха устранена
            if st["status"] == "BLOCKED" and not crisis_preds:
                st["status"] = "IDLE"
                self.logs.append({
                    "step": self.step_num,
                    "type": "info",
                    "text": f"Блокировка с '{n}' снята, подразделение готово к приему задач."
                })

            # Проверяем, завершили ли работу все предшественники
            all_done = all(self.state[p]["status"] in ["DONE", "RECOVERING"] for p in active_preds)
            if all_done:
                if st["status"] == "IDLE":
                    st["status"] = "WORKING"
                    preds_str = ", ".join(active_preds)
                    self.logs.append({
                        "step": self.step_num,
                        "type": "info",
                        "text": f"'{n}' приступил к работе (получены результаты от: {preds_str})."
                    })
                for p in active_preds:
                    active_edges.append((p, n))

        # Если премьера завершена
        if self.state["Премьера (Спектакль)"]["status"] == "DONE" and "Премьера (Спектакль)" in just_finished:
            self.logs.append({
                "step": self.step_num,
                "type": "success",
                "text": "ТРИУМФ: Спектакль успешно выпущен! Генеральный прогон завершен, в зале аншлаг!"
            })

        snapshot = {
            "step": self.step_num,
            "states": copy.deepcopy(self.state),
            "active_edges": list(active_edges)
        }
        self.history.append(snapshot)
        return self.get_full_state()

    def trigger_crisis(self, crisis_type):
        self.crisis_active[crisis_type] = self.step_num
        if crisis_type == "actor":
            self.state["Ведущий актер"]["status"] = "CRISIS"
            self.logs.append({
                "step": self.step_num,
                "type": "danger",
                "text": "ФОРС-МАЖОР: Ведущий актер заболел! Репетиционный процесс парализован."
            })
        elif crisis_type == "workshop":
            self.state["Декорационный цех"]["status"] = "CRISIS"
            # Если цех уже закончил работу, авария повреждает готовые декорации
            if self.state["Декорационный цех"]["progress"] >= self.state["Декорационный цех"]["total_work"]:
                self.state["Декорационный цех"]["progress"] = max(0.0, self.state["Декорационный цех"]["total_work"] - 12.0)
            self.logs.append({
                "step": self.step_num,
                "type": "danger",
                "text": "ФОРС-МАЖОР: ЧП в цехе декораций! Брак материалов, срыв монтажа."
            })

    def resolve_crisis(self, crisis_type="all"):
        if crisis_type == "all":
            self.crisis_active.clear()
        elif crisis_type in self.crisis_active:
            del self.crisis_active[crisis_type]

        if crisis_type in ["actor", "all"]:
            self.G["Ведущий актер"]["Помощник режиссера"]["active"] = False
            self.G["Главный режиссер"]["Дублер премьера"]["active"] = True
            self.G["Костюмерный цех"]["Дублер премьера"]["active"] = True
            self.G["Дублер премьера"]["Помощник режиссера"]["active"] = True
            
            self.state["Дублер премьера"]["status"] = "RECOVERING"
            self.state["Дублер премьера"]["speed"] = 12.0
            self.logs.append({
                "step": self.step_num,
                "type": "recovery",
                "text": "Идеальный сценарий: Главный режиссер активировал Дублера премьера! Связи графа перемаршрутизированы."
            })

        if crisis_type in ["workshop", "all"]:
            self.state["Декорационный цех"]["status"] = "RECOVERING"
            self.state["Декорационный цех"]["speed"] = 14.0
            self.state["Бутафорский цех"]["speed"] = 14.0
            self.logs.append({
                "step": self.step_num,
                "type": "recovery",
                "text": "Идеальный сценарий: Завпост привлек подрядчиков и мобилизовал бутафорский цех!"
            })

        # Мгновенно снимаем блокировку с зависимых узлов
        for n in self.nodes:
            if self.state[n]["status"] == "BLOCKED":
                active_preds = [p for p in self.G.predecessors(n) if self.G[p][n].get("active", True)]
                if not any(self.state[p]["status"] == "CRISIS" for p in active_preds):
                    all_ready = all(self.state[p]["status"] in ["DONE", "RECOVERING"] for p in active_preds)
                    self.state[n]["status"] = "WORKING" if all_ready else "IDLE"
                    self.logs.append({
                        "step": self.step_num,
                        "type": "info",
                        "text": f"Блокировка с '{n}' снята, подразделение возобновило работу."
                    })
            self.logs.append({
                "step": self.step_num,
                "type": "recovery",
                "text": "АНТИКРИЗИС: Завпост привлек подрядчиков и мобилизовал бутафорский цех!"
            })

    def get_full_state(self):
        nodes_data = []
        for n in self.nodes:
            st = self.state[n]
            node_info = self.G.nodes[n]
            nodes_data.append({
                "id": n,
                "label": n,
                "dept": node_info["dept"],
                "dept_color": DEPT_COLORS[node_info["dept"]],
                "status": st["status"],
                "status_color": STATUS_COLORS[st["status"]],
                "progress": st["progress"],
                "total_work": st["total_work"],
                "percent": int((st["progress"] / st["total_work"]) * 100),
                "stress": st["stress"],
                "x": node_info["pos_x"],
                "y": node_info["pos_y"],
                "layer": node_info["layer"]
            })

        edges_data = []
        active_edges_set = set(self.history[-1]["active_edges"]) if self.history else set()
        
        for u, v, data in self.G.edges(data=True):
            is_active = data.get("active", True)
            is_transmitting = (u, v) in active_edges_set
            
            edges_data.append({
                "from": u,
                "to": v,
                "type": data.get("type", "normal"),
                "active": is_active,
                "transmitting": is_transmitting
            })

        premiere_progress = self.state["Премьера (Спектакль)"]["progress"]
        premiere_total = self.state["Премьера (Спектакль)"]["total_work"]
        premiere_pct = int((premiere_progress / premiere_total) * 100)

        return {
            "step": self.step_num,
            "scenario": self.scenario,
            "premiere_percent": premiere_pct,
            "nodes": nodes_data,
            "edges": edges_data,
            "logs": self.logs, # Полная история журнала
            "is_done": self.state["Премьера (Спектакль)"]["status"] == "DONE"
        }
