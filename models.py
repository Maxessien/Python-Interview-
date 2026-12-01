from typing import Dict, TypedDict


Data = Dict[str, Dict[str, int]]


class Analysis(TypedDict):
    frequencies: Dict[str, int]
    total_items: int
    mean_frequency: float
    mean_colors: list[str]
    mode_colors: list[str]
    median_frequency: float
    median_colors: list[str]
    variance: float
    red_probability: float
