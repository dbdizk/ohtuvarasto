import os
from flask import Flask, render_template, request, redirect, url_for, flash
from warehouse_service import WarehouseService

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', os.urandom(32))

service = WarehouseService()


def _parse_float(value):
    try:
        return float(value)
    except ValueError:
        return None


@app.route('/')
def index():
    return render_template('index.html', warehouses=service.get_all())


@app.route('/warehouse/new', methods=['GET', 'POST'])
def new_warehouse():
    if request.method == 'GET':
        return render_template('new_warehouse.html')
    return _handle_create_warehouse()


def _handle_create_warehouse():
    name = request.form.get('name', '').strip()
    capacity = _parse_float(request.form.get('capacity', 0))
    if capacity is None:
        flash('Capacity must be a number', 'error')
        return render_template('new_warehouse.html')
    error = service.validate_new_warehouse(name, capacity)
    if error:
        flash(error, 'error')
        return render_template('new_warehouse.html')
    service.create_warehouse(name, capacity)
    flash(f'Warehouse "{name}" created successfully', 'success')
    return redirect(url_for('index'))


@app.route('/warehouse/<int:warehouse_id>')
def view_warehouse(warehouse_id):
    warehouse_data = service.get_by_id(warehouse_id)
    if not warehouse_data:
        flash('Warehouse not found', 'error')
        return redirect(url_for('index'))
    return render_template('view_warehouse.html', warehouse=warehouse_data)


@app.route('/warehouse/<int:warehouse_id>/edit', methods=['GET', 'POST'])
def edit_warehouse(warehouse_id):
    warehouse_data = service.get_by_id(warehouse_id)
    if not warehouse_data:
        flash('Warehouse not found', 'error')
        return redirect(url_for('index'))
    if request.method == 'GET':
        return render_template('edit_warehouse.html', warehouse=warehouse_data)
    return _handle_edit(warehouse_id, warehouse_data)


def _flash_and_return(msg, category, response):
    flash(msg, category)
    return response


def _handle_edit(warehouse_id, warehouse_data):
    name = request.form.get('name', '').strip()
    capacity = _parse_float(request.form.get('capacity', 0))
    tpl = render_template('edit_warehouse.html', warehouse=warehouse_data)
    if capacity is None:
        return _flash_and_return('Capacity must be a number', 'error', tpl)
    stock = warehouse_data['varasto'].saldo
    error = service.validate_edit(name, capacity, stock)
    if error:
        return _flash_and_return(error, 'error', tpl)
    service.update_warehouse(warehouse_data, name, capacity)
    flash(f'Warehouse "{name}" updated successfully', 'success')
    return redirect(url_for('view_warehouse', warehouse_id=warehouse_id))


@app.route('/warehouse/<int:warehouse_id>/add', methods=['POST'])
def add_products(warehouse_id):
    warehouse_data = service.get_by_id(warehouse_id)
    if not warehouse_data:
        flash('Warehouse not found', 'error')
        return redirect(url_for('index'))
    return _handle_add(warehouse_id, warehouse_data)


def _handle_add(warehouse_id, warehouse_data):
    amount = _parse_float(request.form.get('amount', 0))
    url = redirect(url_for('view_warehouse', warehouse_id=warehouse_id))
    if amount is None:
        return _flash_and_return('Amount must be a number', 'error', url)
    space = warehouse_data['varasto'].paljonko_mahtuu()
    error = service.validate_add(amount, space)
    if error:
        return _flash_and_return(error, 'error', url)
    service.add_products(warehouse_data, amount)
    flash(f'Added {amount} products to warehouse', 'success')
    return url


@app.route('/warehouse/<int:warehouse_id>/remove', methods=['POST'])
def remove_products(warehouse_id):
    warehouse_data = service.get_by_id(warehouse_id)
    if not warehouse_data:
        flash('Warehouse not found', 'error')
        return redirect(url_for('index'))
    return _handle_remove(warehouse_id, warehouse_data)


def _handle_remove(warehouse_id, warehouse_data):
    amount = _parse_float(request.form.get('amount', 0))
    url = redirect(url_for('view_warehouse', warehouse_id=warehouse_id))
    if amount is None:
        return _flash_and_return('Amount must be a number', 'error', url)
    error = service.validate_remove(amount, warehouse_data['varasto'].saldo)
    if error:
        return _flash_and_return(error, 'error', url)
    service.remove_products(warehouse_data, amount)
    flash(f'Removed {amount} products from warehouse', 'success')
    return url


if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG', 'False').lower() == 'true')
