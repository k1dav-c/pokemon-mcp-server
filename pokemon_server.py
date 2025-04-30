from fastmcp import FastMCP
from typing import Optional, Dict, Any
from pydantic import Field
import json

# 匯入你原本的資料與 helper 函式
from Pokemon import (
    get_basic_info,
    get_moves_by_level,
    get_learner_moves,
    get_move_detail_by_name,
    get_ability_detail,
    filter_moves
)

mcp = FastMCP(
    "PokemonServer",
    host="0.0.0.0",
    port=8001,
    log_level="INFO"
)

@mcp.tool(
    name="GetBasicInfoTool",
    description=(
        "根據寶可夢的編號 / 中文名，"
        "回傳寶可夢基本資訊，包括基本描述、屬性、分類、身高、體重、特性、進化資訊(但不包含招式與可學習招式)。"
        "如果找不到符合的寶可夢，會回傳錯誤提示。"
        "適用於想要了解寶可夢基本數據，而不需要招式資訊時。"
    )
)
def basic_info(
    identifier: str = Field(..., description="寶可夢的編號 / 中文名。例如 '1001'、'古簡蝸'")
) -> Dict[str, Any]:
    """
    回傳基本資訊 (描述、屬性、分類、身高、體重、特性、進化資訊)。
    """
    result = get_basic_info(identifier)
    # FastMCP 需要回傳字串，所以這裡還是需要 dumps
    return json.dumps(result, ensure_ascii=False)


@mcp.tool(
    name="GetLevelMovesTool",
    description=(
        "根據寶可夢的編號 / 中文名 和 (選填)的等級，"
        "回傳隨著等級提升可學習到的所有招式清單。"
        "若不指定等級，則回傳該寶可夢所有招式。"
        "若指定等級但該寶可夢沒在此等級學到招式，回傳錯誤訊息。"
        "適用於想知道寶可夢升到某等級時能學哪些招式，或所有招式清單。"
    )
)
def level_moves(
    identifier: str = Field(..., description="寶可夢的編號 / 中文名 。例如 '1001'、'古簡蝸'"),
    level: Optional[str] = Field(
        None,
        description="寶可夢可學習招式的等級。例如 '50'。若不指定，則回傳所有可學習的招式。"
    )
) -> Any:
    """
    回傳隨著等級升級可學到的招式列表 (或指定等級時的招式)。
    """
    result = get_moves_by_level(identifier, level)
    return json.dumps(result, ensure_ascii=False)


@mcp.tool(
    name="GetLearnerMovesTool",
    description=(
        "根據寶可夢的編號 / 中文名，"
        "回傳該寶可夢能用招式學習器(TMs)學到的招式；\n"
        "若該寶可夢沒有可學習招式機或找不到寶可夢 => {'error': '...'}。\n"
        "適用於想知道哪些招式可以用招式機來學。"
    )
)
def learner_moves(
    identifier: str = Field(..., description="寶可夢的編號 / 中文名。例如 '1001'、'古簡蝸'。")
) -> Any:
    """
    回傳可用招式學習器學到的所有招式列表。
    """
    result = get_learner_moves(identifier)
    return json.dumps(result, ensure_ascii=False)


@mcp.tool(
    name="GetMoveDetailTool",
    description=(
        "輸入招式名稱(move_name)，僅可為中文名 (例如 '拍擊')。\n"
        "若找到，回傳該招式完整資料(屬性, 威力, 命中等)；\n"
        "若找不到，回傳 {'error': '...'}。\n"
        "適用於想了解某個招式的屬性、分類、威力、說明等詳細資訊時。"
    )
)
def move_detail(
    move_name: str = Field(..., description="寶可夢招式名稱(中文)")
) -> Dict[str, Any]:
    """
    根據招式名稱查詢其詳細資料 (屬性、威力、分類、說明等)。
    """
    result = get_move_detail_by_name(move_name)
    return json.dumps(result, ensure_ascii=False)


@mcp.tool(
    name="GetAbilityDetailTool",
    description=(
        "輸入特性名稱(ability_name)，可為中文，如'惡臭')。\n"
        "若找到則回傳特性詳細資料，"
        "若找不到則回傳 {'error': '...'}。\n"
        "適用於想了解該特性的功能說明、或有多少寶可夢擁有此特性。"
    )
)
def ability_detail(
    ability_name: str = Field(..., description="寶可夢特性名稱(中文)")
) -> Dict[str, Any]:
    """
    查詢特性詳細資料 (功能說明、擁有此特性的寶可夢列表)。
    """
    result = get_ability_detail(ability_name)
    return json.dumps(result, ensure_ascii=False)


# @mcp.tool(
#     name="FilterMovesTool",
#     description=(
#         "【依多條件篩選招式列表】\n"
#         "可輸入以下可選參數：\n"
#         " - attribute: 屬性(如'一般','火','水','草'...)\n"
#         " - category: 分類(如'物理','特殊','變化')\n"
#         " - power: 威力(如'40','50','120'...)\n\n"
#         "若三個都沒提供 => 回傳 {'error': '請至少指定條件'}\n"
#         "若篩完沒結果 => 回傳 {'error': '沒有符合條件的招式'}\n"
#         "否則 => 回傳 {'moves': [...]}。\n"
#         "適用於想透過屬性/分類/威力篩選出招式清單，例如找'一般屬性物理招式'或'威力=120的變化招式'等。"
#     )
# )
# def filter_moves_tool(
#     attribute: Optional[str] = Field(
#         None,
#         description="招式屬性(如 '一般','格鬥','火','水'...)，若不提供則不以此條件過濾"
#     ),
#     category: Optional[str] = Field(
#         None,
#         description="招式分類(僅能從 '物理','特殊','變化'三者擇一)，若不提供則不以此條件過濾"
#     ),
#     power: Optional[str] = Field(
#         None,
#         description="招式威力(如 '40','50','120'...)，若不提供則不以此條件過濾"
#     )
# ) -> Dict[str, Any]:
#     """
#     依屬性/分類/威力多條件篩選招式列表。
#     """
#     result = filter_moves(attribute, category, power)
#     return json.dumps(result, ensure_ascii=False)


if __name__ == "__main__":
    mcp.run("sse")