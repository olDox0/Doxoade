# doxoade/tests/C.py
from A import feat_alpha
import doxoade.commands.refactor_systems.refactor_utils  # Outro import "sujo"

def consumer_function():
    return feat_alpha(10)