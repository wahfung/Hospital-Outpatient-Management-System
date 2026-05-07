"""Pharmacy serializers."""
from rest_framework import serializers
from .models import DrugCategory, Drug, StockLog


class DrugCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = DrugCategory
        fields = ['id', 'name', 'code']


class DrugSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    stock_status = serializers.CharField(read_only=True)

    class Meta:
        model = Drug
        fields = [
            'id', 'code', 'name', 'generic_name', 'specification',
            'unit', 'price', 'category', 'category_name', 'manufacturer',
            'stock', 'stock_lower_limit', 'stock_upper_limit', 'stock_status',
            'is_active', 'created_at'
        ]


class StockLogSerializer(serializers.ModelSerializer):
    drug_name = serializers.CharField(source='drug.name', read_only=True)
    type_display = serializers.CharField(source='get_type_display', read_only=True)

    class Meta:
        model = StockLog
        fields = [
            'id', 'drug', 'drug_name', 'type', 'type_display',
            'quantity', 'before_stock', 'after_stock',
            'reference_no', 'notes', 'operator', 'created_at'
        ]
