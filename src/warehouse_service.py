from varasto import Varasto


class WarehouseService:
    def __init__(self):
        self._warehouses = {}
        self._next_id = 1

    def get_all(self):
        return self._warehouses

    def get_by_id(self, warehouse_id):
        return self._warehouses.get(warehouse_id)

    def validate_new_warehouse(self, name, capacity):
        if not name:
            return 'Warehouse name is required'
        if capacity <= 0:
            return 'Capacity must be a positive number'
        return None

    def create_warehouse(self, name, capacity):
        warehouse = Varasto(capacity)
        data = {
            'id': self._next_id,
            'name': name,
            'varasto': warehouse,
            'products': {}
        }
        self._warehouses[self._next_id] = data
        self._next_id += 1
        return data

    def validate_edit(self, name, capacity, current_stock):
        if not name:
            return 'Warehouse name is required'
        if capacity <= 0:
            return 'Capacity must be a positive number'
        if capacity < current_stock:
            return f'Cannot reduce capacity below stock ({current_stock})'
        return None

    def update_warehouse(self, warehouse_data, name, capacity):
        warehouse_data['name'] = name
        warehouse_data['varasto'].tilavuus = capacity

    def validate_add_product(self, product_name, amount, space):
        if not product_name:
            return 'Product name is required'
        if amount <= 0:
            return 'Amount must be a positive number'
        if amount > space:
            return f'Cannot add {amount}. Only {space} space available'
        return None

    def add_product(self, warehouse_data, product_name, amount):
        warehouse_data['varasto'].lisaa_varastoon(amount)
        products = warehouse_data['products']
        if product_name in products:
            products[product_name] += amount
        else:
            products[product_name] = amount

    def validate_update_product(self, new_amount, current, space):
        if new_amount < 0:
            return 'Amount cannot be negative'
        diff = new_amount - current
        if diff > space:
            return f'Cannot increase by {diff}. Only {space} available'
        return None

    def _apply_stock_change(self, warehouse_data, diff):
        if diff > 0:
            warehouse_data['varasto'].lisaa_varastoon(diff)
        elif diff < 0:
            warehouse_data['varasto'].ota_varastosta(-diff)

    def update_product(self, warehouse_data, product_name, new_amount):
        products = warehouse_data['products']
        current = products.get(product_name, 0)
        self._apply_stock_change(warehouse_data, new_amount - current)
        if new_amount == 0:
            del products[product_name]
        else:
            products[product_name] = new_amount

    def remove_product(self, warehouse_data, product_name):
        products = warehouse_data['products']
        if product_name in products:
            amount = products[product_name]
            warehouse_data['varasto'].ota_varastosta(amount)
            del products[product_name]
