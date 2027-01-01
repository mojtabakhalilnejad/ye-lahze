"""Small helpers that turn compact level descriptions into contract v1 JSON."""

STAGES = []
TAP, DRAG, ROTATE, SCALE = "tap", "drag", "rotate", "scale"


def R(x, y, w, h):
    return {"x": x, "y": y, "w": w, "h": h}


def S(label, rect=None, sprite=None):
    """A visible state. `sprite` is a suffix; default is the state name."""
    return {"label": label, "rect": rect, "sprite": sprite}


HIDDEN = {"hidden": True}


def is_(obj, state):
    return {"object": obj, "state": state}


def all_(*c):
    return {"all": list(c)}


def any_(*c):
    return {"any": list(c)}


def not_(c):
    return {"not": c}


class Stage:
    def __init__(self, id, chapter, order, mechanic, title, prompt):
        self.head = dict(schemaVersion=1, id=id, chapter=chapter, order=order,
                         mechanic=mechanic, title=title, prompt=prompt)
        self.objects = []
        self.actions = []
        STAGES.append(self)

    def obj(self, id, layer, rect, states, initial=None, role=None):
        out = {}
        for name, st in states.items():
            if st.get("hidden"):
                out[name] = {"hidden": True}
                continue
            sprite = f"{self.head['id']}-{id}-{st['sprite'] or name}"
            out[name] = {"sprite": sprite, "label": st["label"]}
            if st["rect"]:
                out[name]["rect"] = st["rect"]
        o = {"id": id, "layer": layer, "rect": rect,
             "initial": initial or next(iter(states)), "states": out}
        if role:
            o["role"] = role
        self.objects.append(o)

    def act(self, id, gesture, object, label, target=None, when=None,
            set=None, fb=None):
        a = {"id": id, "gesture": gesture, "object": object}
        if target:
            a["target"] = target
        a["label"] = label
        if when:
            a["when"] = when
        if set:
            a["set"] = set
        if fb:
            a["feedback"] = fb
        self.actions.append(a)

    def end(self, win, hints, why, joke, solution):
        self.tail = dict(win=win, hints=hints, why=why, joke=joke,
                         solution=solution)

    def json(self):
        return {**self.head, "objects": self.objects, "actions": self.actions,
                **self.tail}
