# doxoade/research/machine_learning/ml_core/from_scratch/micrograd/__init__.py
"""
Pacote micrograd - Autodiferenciação Atômica em Python Puro.
Inspiração: micrograd do Andrej Karpathy (MIT License)

Módulos:
  - engine: Value (wrapper escalar com gradient tracking)
  - nn: Module, Neuron, Layer, MLP (redes neurais sobre Value)
"""
from .engine import Value
from .nn import Module, Neuron, Layer, MLP

__all__ = ['Value', 'Module', 'Neuron', 'Layer', 'MLP']
