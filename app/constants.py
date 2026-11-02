from enum import Enum


class IndicatorType(str, Enum):
    QUANTITATIVE = "количественный"
    QUALITATIVE = "качественный"


PROJECT_STATUS_ACTIVE = "активен"

REPORT_STATUS_DRAFT = "черновик"
REPORT_STATUS_APPROVED = "утверждён"

ORG_SIZE_MIN = 1
ORG_SIZE_MAX = 50

# диапазон для качественных показателей
QUALITATIVE_MIN = 1
QUALITATIVE_MAX = 5

# значения по умолчанию, в .env их можно поменять
DEFAULT_DEVIATION_THRESHOLD_PCT = 30.0
DEFAULT_MIN_COMPLETENESS = 90

FPG_ID_PATTERN = r"^ФПГ-[0-9]{4}-[0-9]+$"
PSEUDONYM_PATTERN = r"^P-[0-9a-fA-F]{8}$"
