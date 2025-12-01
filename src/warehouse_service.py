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
            'varasto': warehouse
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

    def validate_add(self, amount, space_available):
        if amount <= 0:
            return 'Amount must be a positive number'
        if amount > space_available:
            return f'Cannot add {amount}. Only {space_available} available'
        return None

    def validate_remove(self, amount, current_stock):
        if amount <= 0:
            return 'Amount must be a positive number'
        if amount > current_stock:
            return f'Cannot remove {amount}. Only {current_stock} in stock'
        return None

    def add_products(self, warehouse_data, amount):
        warehouse_data['varasto'].lisaa_varastoon(amount)

    def remove_products(self, warehouse_data, amount):
        warehouse_data['varasto'].ota_varastosta(amount)
