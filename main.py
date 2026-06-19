from abc import ABC, abstractmethod

class VNPayGateway:
    def execute_pay(self, account, amount):
        if account.balance >= amount:
            account.withdraw_for_gateway(amount)
            print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
            return True
        return False

class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        if account.balance >= amount:
            account.withdraw_for_gateway(amount)
            print(f"[Hệ thống Viettel Money]: Đang xử lý giao dịch an toàn cho {account.account_number}...")
            return True
        return False

class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, account_holder: str, initial_balance: float = 0.0):
        self.account_number = account_number
        self._account_holder = account_holder.strip().upper()
        self.__balance = float(initial_balance)

    @property
    def account_holder(self) -> str:
        return self._account_holder

    @account_holder.setter
    def account_holder(self, value: str):
        self._account_holder = value.strip().upper()

    @property
    def balance(self) -> float:
        return self.__balance

    def _set_balance(self, amount: float):
        self.__balance = amount

    @abstractmethod
    def deposit(self, amount: float):
        pass

    @abstractmethod
    def withdraw(self, amount: float):
        pass

    def withdraw_for_gateway(self, amount: float):
        self.__balance -= amount

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name: str):
        cls.bank_name = new_name

class SavingsAccount(BaseAccount):
    def __init__(self, account_number: str, account_holder: str, interest_rate: float, initial_balance: float = 0.0):
        super().__init__(account_number, account_holder, initial_balance)
        self.interest_rate = interest_rate

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền nạp vào phải lớn hơn 0 VND.")
        self._set_balance(self.balance + amount)

    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0 VND.")
        penalty_fee = amount * 0.02
        total_deduction = amount + penalty_fee
        
        if self.balance < total_deduction:
            raise ValueError("Số dư không đủ để chi trả số tiền rút và phí phạt 2%.")
            
        self._set_balance(self.balance - total_deduction)
        return penalty_fee

    def apply_interest(self):
        interest_gained = self.balance * self.interest_rate
        self._set_balance(self.balance + interest_gained)
        return interest_gained

class CreditAccount(BaseAccount):
    def __init__(self, account_number: str, account_holder: str, credit_limit: float, initial_balance: float = 0.0):
        super().__init__(account_number, account_holder, initial_balance)
        self.credit_limit = credit_limit

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0 VND.")
        self._set_balance(self.balance + amount)

    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền cần sử dụng phải lớn hơn 0 VND.")
        
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Giao dịch từ chối! Vượt quá hạn mức thấu chi cho phép.")
            
        self._set_balance(self.balance - amount)

class DigitalPremiumMixin:
    def cashback_reward(self, amount: float) -> float:
        if amount > 5000000:
            return amount * 0.01
        return 0.0

class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number: str, account_holder: str, interest_rate: float, initial_balance: float = 0.0):
        super().__init__(account_number, account_holder, interest_rate, initial_balance)

    def deposit_premium(self, amount: float) -> float:
        self.deposit(amount)
        bonus = self.cashback_reward(amount)
        if bonus > 0:
            self._set_balance(self.balance + bonus)
        return bonus

def process_payment(payment_gateway, account: BaseAccount, amount: float):
    if not hasattr(payment_gateway, "execute_pay") or not callable(getattr(payment_gateway, "execute_pay")):
        raise AttributeError("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")
    
    return payment_gateway.execute_pay(account, amount)

def main():
    accounts = []
    current_account = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            type_choice = input("Chọn loại tài khoản (1-3): ").strip()
            
            acc_num = input("Nhập số tài khoản 10 chữ số: ").strip()
            if not BaseAccount.validate_account_number(acc_num):
                print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                continue
                
            name = input("Nhập tên chủ tài khoản: ")
            
            try:
                if type_choice == "1":
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.06): ").strip())
                    new_acc = SavingsAccount(acc_num, name, rate, 0.0)
                    print(f"\nMở tài khoản Tiết kiệm thành công!\nChủ tài khoản: {new_acc.account_holder}")
                elif type_choice == "2":
                    limit = float(input("Nhập hạn mức tín dụng (ví dụ 20000000): ").strip())
                    new_acc = CreditAccount(acc_num, name, limit, 0.0)
                    print(f"\nMở tài khoản Tín dụng thành công!\nChủ tài khoản: {new_acc.account_holder}")
                elif type_choice == "3":
                    rate = float(input("Nhập lãi suất năm cho ví Đa năng (ví dụ 0.05): ").strip())
                    new_acc = HybridAccount(acc_num, name, rate, 0.0)
                    print(f"\nMở tài khoản Đa năng Hybrid thành công!\nChủ tài khoản: {new_acc.account_holder}")
                else:
                    print("Lựa chọn loại tài khoản không hợp lệ.")
                    continue
                
                accounts.append(new_acc)
                current_account = new_acc
            except ValueError:
                print("Dữ liệu nhập vào sai định dạng số.")

        elif choice == "2":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
                
            print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {type(current_account).__name__}")
            print(f"Ngân hàng: {current_account.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.account_holder}")
            print(f"Số dư: {current_account.balance:,.2f} VND")
            
            if hasattr(current_account, 'interest_rate'):
                print(f"Lãi suất: {current_account.interest_rate * 100}% / năm")
            if hasattr(current_account, 'credit_limit'):
                print(f"Hạn mức thấu chi: {current_account.credit_limit:,.2f} VND")
                
            print(f"MRO Order: {[cls.__name__ for cls in type(current_account).__mro__]}")

        elif choice == "3":
            if not current_account:
                print("Vui lòng kích hoạt tài khoản trước.")
                continue
                
            print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            print("1. Nạp tiền")
            print("2. Rút tiền")
            tx_choice = input("Chọn giao dịch (1-2): ").strip()
            
            try:
                amount = float(input("Nhập số tiền giao dịch: ").strip())
                if tx_choice == "1":
                    if isinstance(current_account, HybridAccount):
                        bonus = current_account.deposit_premium(amount)
                        print(f"Nạp tiền thành công!")
                        if bonus > 0:
                            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({bonus:,.2f} VND) vào tài khoản!")
                    else:
                        current_account.deposit(amount)
                        print("Nạp tiền thành công!")
                    print(f"Số dư mới: {current_account.balance:,.2f} VND")
                    
                elif tx_choice == "2":
                    if isinstance(current_account, SavingsAccount) and not isinstance(current_account, HybridAccount):
                        fee = current_account.withdraw(amount)
                        print(f"Rút tiền thành công!")
                        print(f"Số tiền rút: {amount:,.2f} VND")
                        print(f"Phí phạt rút trước hạn (2%): {fee:,.2f} VND")
                    elif isinstance(current_account, CreditAccount):
                        current_account.withdraw(amount)
                        print("Rút tiền thành công! (Sử dụng hạn mức thấu chi nếu số dư âm)")
                    else:
                        current_account.withdraw(amount)
                        print("Rút tiền thành công!")
                    print(f"Số dư còn lại: {current_account.balance:,.2f} VND")
            except ValueError as e:
                print(f"Lỗi giao dịch: {e}")

        elif choice == "4":
            if not current_account:
                print("Chưa cấu hình tài khoản hiện hành.")
                continue
            
            print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
            if isinstance(current_account, SavingsAccount):
                old_bal = current_account.balance
                interest = current_account.apply_interest()
                print(f"Số dư trước tính lãi: {old_bal:,.2f} VND")
                print(f"Lãi suất năm: {current_account.interest_rate * 100}%")
                print(f"Tiền lãi nhận được: +{interest:,.2f} VND")
                print(f"Số dư mới sau khi cộng lãi: {current_account.balance:,.2f} VND")
            else:
                print("Tính năng không hỗ trợ cho loại tài khoản hiện tại (Chỉ áp dụng với Savings/Hybrid).")

        elif choice == "5":
            if not current_account:
                print("Vui lòng khởi tạo tài khoản hiện tại (A).")
                continue
            if len(accounts) < 2:
                print("Hệ thống cần ít nhất 2 tài khoản để thực hiện so sánh đối ứng.")
                continue
                
            print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(f"Tài khoản hiện tại (A): {current_account.account_holder} (Số dư: {current_account