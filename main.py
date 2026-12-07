__version__ = "1.2.0"

import ast
import math
import operator
import re

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput


Window.clearcolor = (0.06, 0.10, 0.20, 1)

BLUE = (0.12, 0.35, 0.75, 1)
LIGHT_BLUE = (0.18, 0.45, 0.85, 1)
WHITE = (0.96, 0.97, 1, 1)
GREEN = (0.5, 1, 0.7, 1)


def make_label(text, size=dp(17), height=dp(42), color=WHITE, markup=False):
    return Label(text=text, font_size=size, color=color, size_hint_y=None,
                 height=height, halign="center", valign="middle", markup=markup)


def make_button(text, callback, height=dp(52)):
    btn = Button(text=text, font_size=dp(17), size_hint_y=None, height=height,
                 background_normal="", background_color=BLUE)
    btn.bind(on_release=callback)
    return btn


def make_input(hint, multiline=False, input_filter=None):
    return TextInput(hint_text=hint, multiline=multiline, input_filter=input_filter,
                     font_size=dp(18), size_hint_y=None, height=dp(50),
                     padding=(dp(12), dp(12)), background_color=(1, 1, 1, 1),
                     foreground_color=(0.05, 0.08, 0.15, 1),
                     hint_text_color=(0.35, 0.38, 0.45, 1))


class MathsMaster(App):
    def build(self):
        self.sm = ScreenManager()
        self.sm.add_widget(self.home_screen())
        self.sm.add_widget(self.calculator_screen())
        self.sm.add_widget(self.shape_screen("2d"))
        self.sm.add_widget(self.shape_screen("3d"))
        self.sm.add_widget(self.algebra_screen())
        self.sm.current = "home"
        return self.sm

    def page(self, screen_name, title):
        screen = Screen(name=screen_name)
        outer = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        header = BoxLayout(orientation="horizontal", size_hint_y=None,
                           height=dp(48), spacing=dp(8))
        back = Button(text="‹ Back", size_hint_x=None, width=dp(90),
                      font_size=dp(16), background_normal="",
                      background_color=LIGHT_BLUE)
        back.bind(on_release=lambda *_: self.go_home())
        header.add_widget(back)
        header.add_widget(make_label(title, size=dp(21), height=dp(48), markup=True))
        outer.add_widget(header)
        scroll = ScrollView(do_scroll_x=False)
        content = BoxLayout(orientation="vertical", spacing=dp(10),
                            padding=(dp(4), dp(4)), size_hint_y=None)
        content.bind(minimum_height=content.setter("height"))
        scroll.add_widget(content)
        outer.add_widget(scroll)
        screen.add_widget(outer)
        return screen, content

    def go_home(self):
        self.sm.current = "home"

    def home_screen(self):
        screen = Screen(name="home")
        layout = BoxLayout(orientation="vertical", padding=dp(22), spacing=dp(14))
        layout.add_widget(make_label("[b]SIDDHARTH MATHS CALCULATOR[/b]", dp(27), dp(75), markup=True))
        layout.add_widget(make_label("LEARN • CALCULATE • EXPLORE", dp(15), dp(42)))
        layout.add_widget(make_label("Choose a topic to get started", dp(16), dp(42)))
        layout.add_widget(make_button("BASIC CALCULATOR", lambda *_: self.open_screen("calculator")))
        layout.add_widget(make_button("2D SHAPES", lambda *_: self.open_screen("shapes2d")))
        layout.add_widget(make_button("3D SHAPES", lambda *_: self.open_screen("shapes3d")))
        layout.add_widget(make_button("ALGEBRA", lambda *_: self.open_screen("algebra")))
        layout.add_widget(make_label("SIDDHARTH MATHS CALCULATOR • SCHOOL PROJECT", dp(11), dp(45)))
        screen.add_widget(layout)
        return screen

    def open_screen(self, name):
        self.sm.current = name

    # BASIC CALCULATOR: add as many operands as needed.
    def calculator_screen(self):
        screen, content = self.page("calculator", "BASIC CALCULATOR")
        content.add_widget(make_label(
            "Enter numbers. Choose the operation between each pair.",
            dp(15), dp(52)))
        self.calc_rows_box = BoxLayout(orientation="vertical", spacing=dp(8),
                                       size_hint_y=None)
        self.calc_rows_box.bind(minimum_height=self.calc_rows_box.setter("height"))
        content.add_widget(self.calc_rows_box)
        self.calc_rows = []
        self.add_calculator_input()
        self.add_calculator_input()
        content.add_widget(make_button("+ ADD INPUT", self.add_calculator_input))
        content.add_widget(make_button("CALCULATE", self.calculate_basic))
        content.add_widget(make_button("CLEAR ALL", self.clear_calculator))
        self.calc_result = make_label("Result will appear here.", dp(19), dp(80), color=GREEN)
        content.add_widget(self.calc_result)
        content.add_widget(make_label(
            "Operations: +, −, ×, ÷, power (^) and remainder (%). "
            "Normal order of operations is followed.",
            dp(13), dp(65)))
        return screen

    def add_calculator_input(self, *_):
        row = BoxLayout(orientation="horizontal", spacing=dp(8),
                        size_hint_y=None, height=dp(52))
        number = make_input(f"Number {len(self.calc_rows) + 1}", input_filter="float")
        number.size_hint_x = 0.62
        operation = Spinner(text="+", values=("+", "−", "×", "÷", "^", "%"),
                            size_hint_x=0.38, size_hint_y=None,
                            height=dp(50), font_size=dp(17))
        row.add_widget(number)
        row.add_widget(operation)
        self.calc_rows_box.add_widget(row)
        self.calc_rows.append((number, operation))
        # The operation after the final number is not used.
        if len(self.calc_rows) > 1:
            self.calc_rows[-2][1].disabled = False
        operation.disabled = True

    def calculate_basic(self, *_):
        try:
            values = []
            for number, _ in self.calc_rows:
                if not number.text.strip():
                    raise ValueError("Please fill in every number field.")
                values.append(float(number.text))
            parts = [str(values[0])]
            for i in range(1, len(values)):
                symbol = self.calc_rows[i - 1][1].text
                symbol = {"−": "-", "×": "*", "÷": "/"}.get(symbol, symbol)
                parts.extend([symbol, str(values[i])])
            expression = " ".join(parts)
            result = self.safe_numeric_expression(expression)
            self.calc_result.text = f"{expression}\n= {result:g}"
        except ZeroDivisionError:
            self.calc_result.text = "Cannot divide by zero."
        except (ValueError, SyntaxError, OverflowError):
            self.calc_result.text = "Please check the numbers and operations."

    def clear_calculator(self, *_):
        self.calc_rows_box.clear_widgets()
        self.calc_rows = []
        self.add_calculator_input()
        self.add_calculator_input()
        self.calc_result.text = "Result will appear here."

    # 2D AND 3D SHAPES
    def shape_screen(self, dimension):
        is_2d = dimension == "2d"
        name = "shapes2d" if is_2d else "shapes3d"
        title = "2D SHAPES" if is_2d else "3D SHAPES"
        screen, content = self.page(name, title)
        if is_2d:
            shape_names = ("Square", "Rectangle", "Triangle", "Circle",
                           "Parallelogram", "Rhombus", "Regular Hexagon",
                           "Regular Heptagon")
        else:
            shape_names = ("Cube", "Cuboid", "Cylinder", "Cone", "Sphere",
                           "Hemisphere", "Prism", "Pyramid")
        content.add_widget(make_label("Select a shape:", dp(16), dp(38)))
        spinner = Spinner(text=shape_names[0], values=shape_names,
                          size_hint_y=None, height=dp(50), font_size=dp(17))
        content.add_widget(spinner)
        formula = make_label("", dp(15), dp(70))
        content.add_widget(formula)
        fields_box = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        fields_box.bind(minimum_height=fields_box.setter("height"))
        content.add_widget(fields_box)
        result = make_label("Your answer will appear here.", dp(17), dp(95), color=GREEN)
        content.add_widget(make_button("CALCULATE", lambda *_: self.calculate_shape(dimension)))
        content.add_widget(result)
        state = {"dimension": dimension, "spinner": spinner, "formula": formula,
                 "fields_box": fields_box, "fields": {}, "result": result}
        if is_2d:
            self.shape2d_state = state
        else:
            self.shape3d_state = state
        spinner.bind(text=lambda *_: self.update_shape_fields(state))
        self.update_shape_fields(state)
        return screen

    def update_shape_fields(self, state):
        is_2d = state["dimension"] == "2d"
        shape = state["spinner"].text
        box = state["fields_box"]
        box.clear_widgets()
        state["fields"] = {}
        if is_2d:
            definitions = {
                "Square": (["Side"], "Area = side² | Perimeter = 4 × side"),
                "Rectangle": (["Length", "Width"], "Area = length × width | Perimeter = 2(length + width)"),
                "Triangle": (["Base", "Height", "Side A", "Side B", "Side C"], "Area = ½ × base × height | Perimeter = A + B + C"),
                "Circle": (["Radius"], "Area = π × radius² | Circumference = 2 × π × radius"),
                "Parallelogram": (["Base", "Height", "Side"], "Area = base × height | Perimeter = 2(base + side)"),
                "Rhombus": (["Diagonal 1", "Diagonal 2", "Side"], "Area = (diagonal 1 × diagonal 2) ÷ 2 | Perimeter = 4 × side"),
                "Regular Hexagon": (["Side"], "Area = (3√3 ÷ 2) × side² | Perimeter = 6 × side"),
                "Regular Heptagon": (["Side"], "Area = 7 × side² ÷ (4 × tan(π ÷ 7)) | Perimeter = 7 × side"),
            }
        else:
            definitions = {
                "Cube": (["Side"], "Volume = side³ | Total surface area = 6 × side²"),
                "Cuboid": (["Length", "Width", "Height"], "Volume = l × w × h | Total surface area = 2(lw + lh + wh)"),
                "Cylinder": (["Radius", "Height"], "Volume = πr²h | Total surface area = 2πr(r + h)"),
                "Cone": (["Radius", "Height", "Slant Height"], "Volume = πr²h ÷ 3 | Total surface area = πr(r + l)"),
                "Sphere": (["Radius"], "Volume = ⁴⁄₃πr³ | Surface area = 4πr²"),
                "Hemisphere": (["Radius"], "Volume = ⅔πr³ | Total surface area = 3πr²"),
                "Prism": (["Base Area", "Base Perimeter", "Length"], "Volume = base area × length | Total surface area = 2B + PL"),
                "Pyramid": (["Base Area", "Base Perimeter", "Height", "Slant Height"], "Volume = base area × height ÷ 3 | Total surface area = B + ½Pl"),
            }
        labels, formula_text = definitions[shape]
        state["formula"].text = formula_text
        for field_name in labels:
            box.add_widget(make_label(field_name, dp(15), dp(28)))
            field = make_input(f"Enter {field_name.lower()}", input_filter="float")
            box.add_widget(field)
            state["fields"][field_name] = field
        state["result"].text = "Enter dimensions and tap CALCULATE."

    def read_shape_values(self, state):
        values = {}
        for name, widget in state["fields"].items():
            raw = widget.text.strip()
            if not raw:
                raise ValueError("Please fill in all dimensions.")
            value = float(raw)
            if value <= 0:
                raise ValueError("Please enter positive values only.")
            values[name] = value
        return values

    def calculate_shape(self, *_):
        state = self.shape2d_state if self.sm.current == "shapes2d" else self.shape3d_state
        try:
            v = self.read_shape_values(state)
            if state["dimension"] == "2d":
                area, perimeter = self.calculate_2d(state["spinner"].text, v)
                state["result"].text = f"Area = {area:.4g}\nPerimeter = {perimeter:.4g}"
            else:
                volume, surface = self.calculate_3d(state["spinner"].text, v)
                state["result"].text = f"Volume = {volume:.4g}\nSurface area = {surface:.4g}"
        except (ValueError, OverflowError) as exc:
            state["result"].text = str(exc) or "Please check the dimensions."

    @staticmethod
    def calculate_2d(shape, v):
        if shape == "Square":
            s = v["Side"]
            return s*s, 4*s
        if shape == "Rectangle":
            l, w = v["Length"], v["Width"]
            return l*w, 2*(l+w)
        if shape == "Triangle":
            b, h = v["Base"], v["Height"]
            return 0.5*b*h, v["Side A"]+v["Side B"]+v["Side C"]
        if shape == "Circle":
            r = v["Radius"]
            return math.pi*r*r, 2*math.pi*r
        if shape == "Parallelogram":
            b, h, s = v["Base"], v["Height"], v["Side"]
            return b*h, 2*(b+s)
        if shape == "Rhombus":
            d1, d2, s = v["Diagonal 1"], v["Diagonal 2"], v["Side"]
            return d1*d2/2, 4*s
        if shape == "Regular Hexagon":
            s = v["Side"]
            return (3*math.sqrt(3)/2)*s*s, 6*s
        s = v["Side"]
        return 7*s*s/(4*math.tan(math.pi/7)), 7*s

    @staticmethod
    def calculate_3d(shape, v):
        if shape == "Cube":
            s = v["Side"]
            return s**3, 6*s*s
        if shape == "Cuboid":
            l, w, h = v["Length"], v["Width"], v["Height"]
            return l*w*h, 2*(l*w+l*h+w*h)
        if shape == "Cylinder":
            r, h = v["Radius"], v["Height"]
            return math.pi*r*r*h, 2*math.pi*r*(r+h)
        if shape == "Cone":
            r, h, sl = v["Radius"], v["Height"], v["Slant Height"]
            return math.pi*r*r*h/3, math.pi*r*(r+sl)
        if shape == "Sphere":
            r = v["Radius"]
            return 4*math.pi*r**3/3, 4*math.pi*r*r
        if shape == "Hemisphere":
            r = v["Radius"]
            return 2*math.pi*r**3/3, 3*math.pi*r*r
        if shape == "Prism":
            b, p, length = v["Base Area"], v["Base Perimeter"], v["Length"]
            return b*length, 2*b+p*length
        b, p, h, sl = v["Base Area"], v["Base Perimeter"], v["Height"], v["Slant Height"]
        return b*h/3, b+0.5*p*sl

    # ALGEBRA: supports x, y, z; only variables present are requested.
    def algebra_screen(self):
        screen, content = self.page("algebra", "ALGEBRA")
        content.add_widget(make_label(
            "Evaluate expressions using x, y and z. Use any one, two or all three.",
            dp(15), dp(58)))
        content.add_widget(make_label(
            "Examples: 2x + 5 | 2x + 3y | x² + y² + z²",
            dp(14), dp(48)))
        self.algebra_expression = TextInput(
            hint_text="Enter expression, e.g. 2x + 3y + 4z",
            multiline=False, font_size=dp(18), size_hint_y=None,
            height=dp(54), padding=(dp(12), dp(12)),
            background_color=(1, 1, 1, 1),
            foreground_color=(0.05, 0.08, 0.15, 1))
        content.add_widget(self.algebra_expression)
        self.algebra_variable_box = BoxLayout(
            orientation="vertical", spacing=dp(6), size_hint_y=None)
        self.algebra_variable_box.bind(
            minimum_height=self.algebra_variable_box.setter("height"))
        content.add_widget(self.algebra_variable_box)
        self.algebra_inputs = {}
        self.algebra_expression.bind(text=self.update_algebra_variables)
        self.update_algebra_variables()
        content.add_widget(make_button("EVALUATE", self.evaluate_algebra))
        content.add_widget(make_button("CLEAR", self.clear_algebra))
        self.algebra_result = make_label("Answer will appear here.", dp(17), dp(90), color=GREEN)
        content.add_widget(self.algebra_result)
        content.add_widget(make_label(
            "Type 2x or 2*x. Use ^ or ** for powers and parentheses for grouping.",
            dp(13), dp(60)))
        return screen

    def algebra_variables_in_expression(self):
        expression = self.algebra_expression.text.lower()
        return [v for v in ("x", "y", "z") if re.search(rf"\b{v}\b", expression)]

    def update_algebra_variables(self, *_):
        variables = self.algebra_variables_in_expression()
        old = self.algebra_inputs.copy()
        self.algebra_variable_box.clear_widgets()
        self.algebra_inputs = {}
        if not variables:
            self.algebra_variable_box.add_widget(
                make_label("No variables detected. Enter x, y or z to use variables.", dp(13), dp(42)))
            return
        for var in variables:
            self.algebra_variable_box.add_widget(make_label(f"Value of {var}", dp(15), dp(30)))
            field = make_input(f"Enter value of {var}", input_filter="float")
            if var in old:
                field.text = old[var].text
            self.algebra_variable_box.add_widget(field)
            self.algebra_inputs[var] = field

    def clear_algebra(self, *_):
        self.algebra_expression.text = ""
        self.algebra_result.text = "Answer will appear here."

    def evaluate_algebra(self, *_):
        expression = self.algebra_expression.text.strip()
        if not expression:
            self.algebra_result.text = "Please enter an expression."
            return
        try:
            variables = self.algebra_variables_in_expression()
            values = {}
            for var in variables:
                raw = self.algebra_inputs[var].text.strip()
                if not raw:
                    raise ValueError(f"Please enter a value for {var}.")
                values[var] = float(raw)
            result = self.safe_expression(expression, values)
            used = ", ".join(f"{v} = {values[v]:g}" for v in variables)
            self.algebra_result.text = (f"When {used}\nAnswer = {result:g}"
                                         if variables else f"Answer = {result:g}")
        except ZeroDivisionError:
            self.algebra_result.text = "Cannot divide by zero."
        except (ValueError, SyntaxError, TypeError, OverflowError):
            self.algebra_result.text = "Invalid expression or variable value. Please check your entry."

    @staticmethod
    def normalize_expression(expression):
        expression = expression.strip().lower()
        expression = expression.replace("×", "*").replace("÷", "/")
        expression = expression.replace("−", "-").replace("–", "-")
        expression = expression.replace("^", "**").replace("²", "**2").replace("³", "**3")
        # Implicit multiplication: 2x, 3y, 2(x+1), (x+1)(y+1).
        expression = re.sub(r"(?<=\d)\s*(?=[xyz])", "*", expression)
        expression = re.sub(r"(?<=[xyz])\s*(?=\()", "*", expression)
        expression = re.sub(r"(?<=\))\s*(?=[xyz(0-9])", "*", expression)
        expression = re.sub(r"(?<=[xyz])\s*(?=\d)", "*", expression)
        expression = re.sub(r"(?<=\d)\s*(?=\()", "*", expression)
        return expression

    @staticmethod
    def safe_numeric_expression(expression):
        return MathsMaster.safe_expression(expression, {})

    @staticmethod
    def safe_expression(expression, values):
        tree = ast.parse(MathsMaster.normalize_expression(expression), mode="eval")
        binary_ops = {ast.Add: operator.add, ast.Sub: operator.sub,
                      ast.Mult: operator.mul, ast.Div: operator.truediv,
                      ast.Pow: operator.pow, ast.Mod: operator.mod}
        unary_ops = {ast.UAdd: operator.pos, ast.USub: operator.neg}

        def evaluate(node):
            if isinstance(node, ast.Expression):
                return evaluate(node.body)
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.Name) and node.id in values:
                return values[node.id]
            if isinstance(node, ast.BinOp) and type(node.op) in binary_ops:
                left, right = evaluate(node.left), evaluate(node.right)
                if isinstance(node.op, ast.Pow) and abs(right) > 100:
                    raise ValueError("Power too large")
                result = binary_ops[type(node.op)](left, right)
                if abs(float(result)) > 1e100:
                    raise ValueError("Result too large")
                return result
            if isinstance(node, ast.UnaryOp) and type(node.op) in unary_ops:
                return unary_ops[type(node.op)](evaluate(node.operand))
            raise ValueError("Unsupported expression")

        result = evaluate(tree)
        if not math.isfinite(float(result)):
            raise ValueError("Invalid result")
        return result


if __name__ == "__main__":
    MathsMaster().run()
