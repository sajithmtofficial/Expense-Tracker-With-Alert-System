from flask import Flask, render_template, request, redirect
from datetime import datetime

app = Flask(__name__)

# 💾 Temporary in-memory data (resets when restarted)
balance = 0
expenses = []


@app.route('/')
def home():
    month = datetime.now().strftime("%B %Y")

    # Sort expenses (latest first)
    sorted_expenses = sorted(expenses, key=lambda x: x['date_obj'], reverse=True)

    categories = [e['item'] for e in sorted_expenses]
    values = [e['cost'] for e in sorted_expenses]

    # ⚠️ Alerts
    low_balance = balance < 500 and balance >= 0
    over_expense = balance < 0  # ✅ Trigger when balance goes negative

    print("💰 Balance:", balance, "| Low Balance:", low_balance, "| Over Expense:", over_expense)

    return render_template(
        'index.html',
        balance=balance,
        expenses=sorted_expenses,
        categories=categories,
        values=values,
        month=month,
        low_balance=low_balance,
        over_expense=over_expense
    )


@app.route('/add', methods=['POST'])
def add_income():
    global balance
    amount = request.form.get('amount', type=int)
    if amount:
        balance += amount
        print(f"➕ Added income ₹{amount} | New balance ₹{balance}")
    return redirect('/')


@app.route('/remove', methods=['POST'])
def add_expense():
    global balance
    item = request.form.get('item')
    cost = request.form.get('cost', type=int)
    if item and cost:
        now = datetime.now()
        expenses.append({
            'item': item,
            'cost': cost,
            'date': now.strftime("🗓️ %d %b %Y, %I:%M %p"),
            'date_obj': now
        })
        balance -= cost
        print(f"➖ Added expense '{item}' ₹{cost} | New balance ₹{balance}")
    return redirect('/')


@app.route('/clear/<item>')
def clear_expense(item):
    global expenses, balance
    for e in expenses:
        if e['item'] == item:
            balance += e['cost']
            expenses.remove(e)
            print(f"🗑 Cleared expense '{item}' | New balance ₹{balance}")
            break
    return redirect('/')


@app.route('/clear_all')
def clear_all():
    global expenses, balance
    total_spent = sum(e['cost'] for e in expenses)
    balance += total_spent
    expenses.clear()
    print("🧹 Cleared all expenses | Balance restored:", balance)
    return redirect('/')


@app.route('/reset_all')
def reset_all():
    """Reset everything — balance and expenses."""
    global balance, expenses
    balance = 0
    expenses.clear()
    print("🔄 Reset all | Balance:", balance)
    return redirect('/')


if __name__ == '__main__':
    print("🚀 Sajith’s Expense Tracker running at http://127.0.0.1:5000")
    app.run(debug=True)
