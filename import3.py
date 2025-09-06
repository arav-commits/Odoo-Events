import sys
import os
import json
import hashlib
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QLineEdit, QPushButton, QLabel, QGridLayout, QMessageBox, QDialog,
    QDialogButtonBox, QFormLayout, QComboBox, QTextEdit, QScrollArea
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

USERS_FILE = "users.json"


# ----------------------------
# Utilities (users storage + password hashing)
# ----------------------------
def load_users():
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


# ----------------------------
# Sample data
# ----------------------------
PRODUCTS = {
    "electronics": [
        {"id": 1, "name": "Wireless Earbuds", "price": 79.99, "description": "High-quality wireless earbuds with noise cancellation"},
        {"id": 2, "name": "Smart Watch", "price": 199.99, "description": "Fitness tracker with heart rate monitor"},
        {"id": 3, "name": "Bluetooth Speaker", "price": 49.99, "description": "Portable speaker with 10-hour battery"}
    ],
    "kitchen": [
        {"id": 4, "name": "Air Fryer", "price": 89.99, "description": "Digital air fryer with multiple cooking functions"},
        {"id": 5, "name": "Coffee Maker", "price": 59.99, "description": "Programmable coffee maker with thermal carafe"},
        {"id": 6, "name": "Stand Mixer", "price": 249.99, "description": "Professional stand mixer with multiple attachments"}
    ],
    "home": [
        {"id": 7, "name": "Desk Lamp", "price": 39.99, "description": "LED desk lamp with adjustable brightness"},
        {"id": 8, "name": "Throw Pillow", "price": 24.99, "description": "Decorative pillow with velvet cover"},
        {"id": 9, "name": "Wall Art", "price": 69.99, "description": "Canvas print of modern abstract art"}
    ],
    "books": [
        {"id": 10, "name": "Python Programming", "price": 39.99, "description": "Comprehensive guide to Python programming"},
        {"id": 11, "name": "Cooking Essentials", "price": 29.99, "description": "Collection of essential recipes for home cooks"},
        {"id": 12, "name": "Interior Design Guide", "price": 24.99, "description": "Tips and tricks for home decoration"}
    ]
}
CATEGORIES = ["electronics", "kitchen", "home", "books"]


# ----------------------------
# Stylesheet for app beautification
# ----------------------------
APP_STYLE = """
QWidget {
    background: #f5f7fb;
    font-family: "Segoe UI", Arial;
}
QLabel#title {
    color: #2b2f4a;
}
QLineEdit, QTextEdit, QComboBox {
    background: white;
    border: 1px solid #d6dbe9;
    padding: 6px;
    border-radius: 6px;
}
QPushButton {
    background: #5b8def;
    color: white;
    border-radius: 8px;
    padding: 8px 12px;
    font-weight: 600;
}
QPushButton#secondary {
    background: #e8eefc;
    color: #2b2f4a;
    border: 1px solid #d6dbe9;
}
QPushButton:hover { opacity: 0.95; }
QScrollArea { background: transparent; border: none; }
"""


# ----------------------------
# Login Screen (with Register link)
# ----------------------------
class LoginScreen(QWidget):
    def _init_(self, parent=None, users=None):
        super()._init_(parent)
        self.parent = parent
        self.users = users or {}
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(36, 24, 36, 24)
        layout.setSpacing(12)

        title = QLabel("MarketPlace")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 28, QFont.Bold))
        layout.addWidget(title)

        subtitle = QLabel("Buy & Sell — second-hand, sustainably")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(QFont("Arial", 10))
        subtitle.setStyleSheet("color: #6b7280;")
        layout.addWidget(subtitle)

        layout.addSpacing(10)

        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignLeft)
        form_layout.setFormAlignment(Qt.AlignHCenter | Qt.AlignTop)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("username or email")
        form_layout.addRow("Username:", self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("password")
        self.password_input.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Password:", self.password_input)

        layout.addLayout(form_layout)

        btn_layout = QHBoxLayout()
        login_btn = QPushButton("Login")
        login_btn.clicked.connect(self.handle_login)
        btn_layout.addWidget(login_btn)

        register_btn = QPushButton("Register")
        register_btn.setObjectName("secondary")
        register_btn.clicked.connect(lambda: self.parent.show_screen("register"))
        btn_layout.addWidget(register_btn)

        layout.addLayout(btn_layout)

        demo_label = QLabel("Demo account → username: admin | password: admin")
        demo_label.setAlignment(Qt.AlignCenter)
        demo_label.setStyleSheet("color: #9aa3bf;")
        layout.addWidget(demo_label)

        self.setLayout(layout)

    def handle_login(self):
        username = self.username_input.text().strip().lower()
        password = self.password_input.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Invalid", "Please enter both username and password.")
            return

        users = load_users()
        user = users.get(username)
        if user and user.get("password") == hash_password(password):
            # login success
            self.parent.user_data = {"username": username, "name": user.get("name", username), "email": user.get("email", "")}
            self.parent.show_screen("search")
        else:
            QMessageBox.warning(self, "Login Failed", "Invalid username or password.")


# ----------------------------
# Register Screen
# ----------------------------
class RegisterScreen(QWidget):
    def _init_(self, parent=None):
        super()._init_(parent)
        self.parent = parent
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(36, 24, 36, 24)
        layout.setSpacing(10)

        title = QLabel("Create an account")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        self.name_input = QLineEdit()
        form.addRow("Full name:", self.name_input)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("you@example.com")
        form.addRow("Email:", self.email_input)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("choose a username")
        form.addRow("Username:", self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        form.addRow("Password:", self.password_input)

        self.password_confirm_input = QLineEdit()
        self.password_confirm_input.setEchoMode(QLineEdit.Password)
        form.addRow("Confirm password:", self.password_confirm_input)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        register_btn = QPushButton("Register & Login")
        register_btn.clicked.connect(self.handle_register)
        btn_layout.addWidget(register_btn)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(lambda: self.parent.show_screen("login"))
        btn_layout.addWidget(cancel_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def handle_register(self):
        name = self.name_input.text().strip()
        email = self.email_input.text().strip().lower()
        username = self.username_input.text().strip().lower()
        password = self.password_input.text()
        confirm = self.password_confirm_input.text()

        if not username or not password:
            QMessageBox.warning(self, "Invalid", "Username and password are required.")
            return
        if password != confirm:
            QMessageBox.warning(self, "Invalid", "Passwords do not match.")
            return
        users = load_users()
        if username in users:
            QMessageBox.warning(self, "Invalid", "Username already exists. Choose a different one.")
            return

        users[username] = {
            "name": name or username,
            "email": email,
            "password": hash_password(password)
        }
        save_users(users)
        QMessageBox.information(self, "Registered", f"Account created for '{username}'. You are now logged in.")
        self.parent.user_data = {"username": username, "name": name or username, "email": email}
        self.parent.show_screen("search")


# ----------------------------
# Product Dialog (unchanged, small style)
# ----------------------------
class ProductDialog(QDialog):
    def _init_(self, parent=None):
        super()._init_(parent)
        self.setWindowTitle("Add New Product")
        self.setModal(True)
        self.initUI()

    def initUI(self):
        layout = QFormLayout(self)

        self.name_input = QLineEdit()
        layout.addRow("Product Name:", self.name_input)

        self.price_input = QLineEdit()
        self.price_input.setPlaceholderText("e.g., 49.99")
        layout.addRow("Price:", self.price_input)

        self.category_input = QComboBox()
        self.category_input.addItems(CATEGORIES)
        layout.addRow("Category:", self.category_input)

        self.description_input = QTextEdit()
        layout.addRow("Description:", self.description_input)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.on_accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def on_accept(self):
        name = self.name_input.text().strip()
        price_text = self.price_input.text().strip()
        if not name or not price_text:
            QMessageBox.warning(self, "Invalid", "Please enter product name and price.")
            return
        try:
            float(price_text)
        except ValueError:
            QMessageBox.warning(self, "Invalid", "Price must be a number.")
            return
        self.accept()

    def get_data(self):
        return {
            "name": self.name_input.text().strip(),
            "price": float(self.price_input.text().strip()),
            "category": self.category_input.currentText(),
            "description": self.description_input.toPlainText().strip()
        }


# ----------------------------
# Search/Browse Screen (improved header)
# ----------------------------
class SearchScreen(QWidget):
    def _init_(self, parent=None):
        super()._init_(parent)
        self.parent = parent
        self.cart_items = {}
        self.initUI()

    def initUI(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(18, 12, 18, 12)

        # header row: title + user info + cart
        header_layout = QHBoxLayout()
        title = QLabel("EcoFinds Marketplace")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        header_layout.addWidget(title, stretch=1)

        self.user_label = QLabel("Not logged in")
        self.user_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        header_layout.addWidget(self.user_label)

        main_layout.addLayout(header_layout)

        # search area
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search products or descriptions...")
        self.search_input.returnPressed.connect(self.search_products)
        search_layout.addWidget(self.search_input, stretch=1)

        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.search_products)
        search_layout.addWidget(search_btn)

        self.cart_btn = QPushButton("Cart (0)")
        self.cart_btn.clicked.connect(self.show_cart)
        search_layout.addWidget(self.cart_btn)

        main_layout.addLayout(search_layout)

        # categories row
        cat_layout = QHBoxLayout()
        for cat in CATEGORIES:
            b = QPushButton(cat.capitalize())
            b.setObjectName("secondary")
            b.clicked.connect(lambda _, c=cat: self.show_category(c))
            cat_layout.addWidget(b)
        main_layout.addLayout(cat_layout)

        # add product + grid
        add_layout = QHBoxLayout()
        add_btn = QPushButton("+ Add Product")
        add_btn.clicked.connect(self.add_product)
        add_layout.addWidget(add_btn, alignment=Qt.AlignLeft)
        main_layout.addLayout(add_layout)

        self.products_scroll = QScrollArea()
        self.products_widget = QWidget()
        self.products_layout = QGridLayout(self.products_widget)
        self.products_layout.setContentsMargins(8, 8, 8, 8)
        self.products_layout.setSpacing(12)
        self.products_scroll.setWidget(self.products_widget)
        self.products_scroll.setWidgetResizable(True)
        main_layout.addWidget(self.products_scroll, stretch=1)

        self.setLayout(main_layout)
        self.refresh_user_info()
        self.show_products(PRODUCTS)

    def refresh_user_info(self):
        ud = getattr(self.parent, "user_data", {})
        if ud:
            self.user_label.setText(f"Hello, {ud.get('name', ud.get('username'))}")
        else:
            self.user_label.setText("Not logged in")

    def update_cart_count(self):
        total = sum(self.cart_items.values())
        self.cart_btn.setText(f"Cart ({total})")

    def add_to_cart(self, product):
        pid = product["id"]
        self.cart_items[pid] = self.cart_items.get(pid, 0) + 1
        self.update_cart_count()

    def show_products(self, products_dict):
        # clear existing widgets
        for i in reversed(range(self.products_layout.count())):
            w = self.products_layout.itemAt(i).widget()
            if w:
                w.setParent(None)

        row, col = 0, 0
        any_items = False
        for _, products in products_dict.items():
            for p in products:
                any_items = True
                card = self.create_product_card(p)
                self.products_layout.addWidget(card, row, col)
                col += 1
                if col > 2:
                    col = 0
                    row += 1

        if not any_items:
            self.products_layout.addWidget(QLabel("No products found."), 0, 0)

    def create_product_card(self, product):
        card = QWidget()
        card.setStyleSheet("background:white; border-radius:8px; padding:10px;")
        layout = QVBoxLayout(card)
        name = QLabel(product["name"])
        name.setFont(QFont("Arial", 12, QFont.Bold))
        layout.addWidget(name)
        layout.addSpacing(4)

        price = QLabel(f"${product['price']:.2f}")
        price.setFont(QFont("Arial", 11))
        layout.addWidget(price)

        desc = QLabel(product["description"])
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #556070;")
        layout.addWidget(desc)

        btn_row = QHBoxLayout()
        add_btn = QPushButton("Add to Cart")
        add_btn.clicked.connect(lambda _, p=product: self.add_to_cart(p))
        btn_row.addWidget(add_btn)

        view_btn = QPushButton("Details")
        view_btn.setObjectName("secondary")
        view_btn.clicked.connect(lambda _, p=product: QMessageBox.information(self, "Product", f"{p['name']}\n\n{p['description']}\n\nPrice: ${p['price']:.2f}"))
        btn_row.addWidget(view_btn)

        layout.addLayout(btn_row)
        return card

    def search_products(self):
        query = self.search_input.text().strip().lower()
        if not query:
            self.show_products(PRODUCTS)
            return
        results = {}
        for cat, prods in PRODUCTS.items():
            filtered = [p for p in prods if query in p["name"].lower() or query in p["description"].lower()]
            if filtered:
                results[cat] = filtered
        self.show_products(results)

    def show_cart(self):
        if not self.cart_items:
            QMessageBox.information(self, "Cart", "Your cart is empty.")
            return
        by_id = {p["id"]: p for plist in PRODUCTS.values() for p in plist}
        lines = []
        total = 0.0
        for pid, qty in self.cart_items.items():
            p = by_id.get(pid)
            if p:
                line_total = p["price"] * qty
                total += line_total
                lines.append(f"{p['name']} x{qty} = ${line_total:.2f}")
        lines.append(f"\nTotal: ${total:.2f}")
        QMessageBox.information(self, "Cart", "\n".join(lines))

    def show_category(self, category):
        self.show_products({category: PRODUCTS.get(category, [])})

    def add_product(self):
        dialog = ProductDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            max_id = max((p["id"] for cat in PRODUCTS.values() for p in cat), default=0)
            new_product = {"id": max_id + 1, **data}
            PRODUCTS[data["category"]].append(new_product)
            self.show_products(PRODUCTS)
            QMessageBox.information(self, "Added", f"Product '{data['name']}' added.")


# ----------------------------
# Dashboard screen (simple)
# ----------------------------
class DashboardScreen(QWidget):
    def _init_(self, parent=None):
        super()._init_(parent)
        self.parent = parent
        layout = QVBoxLayout(self)
        title = QLabel("Dashboard")
        title.setFont(QFont("Arial", 20, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        info = QLabel("Quick links and stats will go here.")
        info.setAlignment(Qt.AlignCenter)
        layout.addWidget(info)

        back_btn = QPushButton("Back to Browse")
        back_btn.clicked.connect(lambda: self.parent.show_screen("search"))
        layout.addWidget(back_btn)


# ----------------------------
# Main Window (stacked screens)
# ----------------------------
class MainWindow(QMainWindow):
    def _init_(self):
        super()._init_()
        self.setWindowTitle("EcoFinds — Marketplace")
        self.resize(980, 720)
        self.setStyleSheet(APP_STYLE)

        # load users
        self.users = load_users()
        # seed a demo user if none exists
        if not self.users:
            demo_pass = hash_password("admin")
            self.users["admin"] = {"name": "Demo Admin", "email": "admin@example.com", "password": demo_pass}
            save_users(self.users)

        self.user_data = {}

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.login_screen = LoginScreen(self, users=self.users)
        self.register_screen = RegisterScreen(self)
        self.search_screen = SearchScreen(self)
        self.dashboard_screen = DashboardScreen(self)

        self.stack.addWidget(self.login_screen)     # index 0
        self.stack.addWidget(self.register_screen)  # index 1
        self.stack.addWidget(self.search_screen)    # index 2
        self.stack.addWidget(self.dashboard_screen) # index 3

        self.screen_indices = {"login": 0, "register": 1, "search": 2, "dashboard": 3}
        self.show_screen("login")

    def show_screen(self, name: str):
        idx = self.screen_indices.get(name, 0)
        # refresh user info if switching to search
        if name == "search":
            # reload users (in case of new registration)
            self.users = load_users()
            self.search_screen.refresh_user_info()
        self.stack.setCurrentIndex(idx)


# ----------------------------
# Entry point
# ----------------------------
if _name_ == "_main_":
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())
