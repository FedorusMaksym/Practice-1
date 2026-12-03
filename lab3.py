from dataclasses import dataclass
from typing import Dict, List


@dataclass
class Product:
    id: int
    name: str
    price: float
    stock: int


class Store:
    def __init__(self, products: List[Product], admin_pin: str = "1234") -> None:
        self._products: Dict[int, Product] = {p.id: p for p in products}
        self._cart: Dict[int, int] = {}  # product_id -> quantity
        self._admin_pin = admin_pin
        # Лямбда-функція для форматування ціни у вигляд xxx.xxгрн
        self.format_price = lambda amount: f"{amount:.2f}грн"

    def catalog_sorted_by_price(self, descending: bool = False) -> List[Product]:
        # Лямбда для сортування товарів за ціною
        return sorted(
            self._products.values(),
            key=lambda item: item.price,
            reverse=descending,
        )

    def add_to_cart(self, product_id: int, quantity: int) -> tuple[bool, str]:
        product = self._products.get(product_id)
        if not product:
            return False, "Товар з таким ID не знайдено."
        if quantity <= 0:
            return False, "Кількість має бути більшою за 0."

        in_cart = self._cart.get(product_id, 0)
        if in_cart + quantity > product.stock:
            return False, f"Недостатньо товару на складі. Доступно: {product.stock - in_cart} шт."

        self._cart[product_id] = in_cart + quantity
        return True, f"Додано до кошика: {product.name} ({quantity} шт.)"

    def remove_from_cart(self, product_id: int, quantity: int | None = None) -> tuple[bool, str]:
        if product_id not in self._cart:
            return False, "Цього товару немає в кошику."

        product = self._products[product_id]
        current_qty = self._cart[product_id]

        if quantity is None or quantity >= current_qty:
            del self._cart[product_id]
            return True, f"Видалено '{product.name}' з кошика."

        if quantity <= 0:
            return False, "Кількість для видалення має бути більшою за 0."

        self._cart[product_id] = current_qty - quantity
        return True, f"Зменшено кількість '{product.name}' на {quantity} шт."

    def get_cart_items(self) -> List[tuple[Product, int, float]]:
        # Лямбда для обчислення вартості позиції
        line_total = lambda prod, qty: prod.price * qty
        result = []
        for prod_id, qty in self._cart.items():
            prod = self._products[prod_id]
            result.append((prod, qty, line_total(prod, qty)))
        return result

    def get_cart_total(self) -> float:
        # Лямбда для підсумовування кошика
        return sum(map(lambda entry: entry[2], self.get_cart_items()))

    def checkout(self) -> tuple[bool, str]:
        items = self.get_cart_items()
        if not items:
            return False, "Кошик порожній. Нічого купувати."

        for prod, qty, _ in items:
            if qty > prod.stock:
                return False, f"Помилка: для '{prod.name}' залишилось лише {prod.stock} шт."

        for prod, qty, _ in items:
            prod.stock -= qty

        total_formatted = self.format_price(self.get_cart_total())
        self._cart.clear()
        return True, f"Покупку успішно оформлено! Сума до сплати: {total_formatted}"

    def check_admin(self, pin: str) -> bool:
        return pin == self._admin_pin

    def get_stock_report(self) -> List[Product]:
        # Лямбда для фільтрації товарів із залишком > 0 або всіх товарів
        return list(filter(lambda p: p.stock >= 0, self._products.values()))


def print_catalog(store: Store, descending: bool = False) -> None:
    print("\n--- КАТАЛОГ ТОВАРІВ ---")
    for p in store.catalog_sorted_by_price(descending=descending):
        print(f"[{p.id}] {p.name} — {store.format_price(p.price)} (в наявності: {p.stock} шт.)")


def print_cart(store: Store) -> None:
    print("\n--- КОШИК ---")
    items = store.get_cart_items()
    if not items:
        print("Кошик порожній.")
        return
    for p, qty, subtotal in items:
        print(f"[{p.id}] {p.name} | {qty} шт. x {store.format_price(p.price)} = {store.format_price(subtotal)}")
    print(f"Разом: {store.format_price(store.get_cart_total())}")


def admin_menu(store: Store) -> None:
    pin = input("Введіть PIN адміністратора: ").strip()
    if not store.check_admin(pin):
        print("Невірний PIN-код. Доступ заборонено.")
        return

    print("\n--- ЗАЛИШКИ НА СКЛАДІ (АДМІНІСТРАТОР) ---")
    for p in store.get_stock_report():
        print(f"[{p.id}] {p.name} | Ціна: {store.format_price(p.price)} | Залишок: {p.stock} шт.")


def read_int(prompt: str) -> int | None:
    raw = input(prompt).strip()
    try:
        return int(raw)
    except ValueError:
        print("Помилка: введіть ціле число.")
        return None


def main() -> None:
    initial_products = [
        Product(1, "Механічна клавіатура", 1850.0, 8),
        Product(2, "Ігрова миша", 940.5, 15),
        Product(3, "Килимок XL", 420.0, 20),
        Product(4, "USB-хаб Type-C", 615.75, 10),
        Product(5, "Навушники дротові", 1290.0, 6),
    ]
    store = Store(initial_products, admin_pin="2026")

    while True:
        print("\n=== МІНІ-МАГАЗИН ===")
        print("1. Переглянути каталог товарів")
        print("2. Додати товар у кошик")
        print("3. Видалити товар з кошика")
        print("4. Переглянути кошик і купити товари")
        print("5. Увійти як адміністратор (переглянути залишки)")
        print("0. Вихід")

        choice = input("Оберіть дію: ").strip()

        if choice == "1":
            order = input("Сортувати за ціною спаданням? (y/n): ").strip().lower() == "y"
            print_catalog(store, descending=order)

        elif choice == "2":
            print_catalog(store)
            prod_id = read_int("Введіть ID товару: ")
            qty = read_int("Введіть кількість: ")
            if prod_id is not None and qty is not None:
                _, msg = store.add_to_cart(prod_id, qty)
                print(msg)

        elif choice == "3":
            print_cart(store)
            if store.get_cart_items():
                prod_id = read_int("Введіть ID товару для видалення: ")
                if prod_id is not None:
                    qty_raw = input("Скільки штук видалити (Enter — видалити позицію повністю): ").strip()
                    if qty_raw == "":
                        _, msg = store.remove_from_cart(prod_id, None)
                        print(msg)
                    else:
                        try:
                            qty = int(qty_raw)
                            _, msg = store.remove_from_cart(prod_id, qty)
                            print(msg)
                        except ValueError:
                            print("Помилка: введіть коректне число.")

        elif choice == "4":
            print_cart(store)
            if store.get_cart_items():
                confirm = input("Підтвердити покупку? (y/n): ").strip().lower()
                if confirm == "y":
                    _, msg = store.checkout()
                    print(msg)
                else:
                    print("Покупку скасовано.")

        elif choice == "5":
            admin_menu(store)

        elif choice == "0":
            print("До зустрічі!")
            break

        else:
            print("Невідома команда. Спробуйте ще раз.")


if __name__ == "__main__":
    main()