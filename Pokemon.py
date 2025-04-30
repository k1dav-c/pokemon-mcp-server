from pydantic import BaseModel, Field
from typing import Optional
from langchain.tools import BaseTool
from langchain.callbacks.manager import CallbackManagerForToolRun, AsyncCallbackManagerForToolRun
from typing import Dict, Any, Type
import json
import os
current_dir = os.path.dirname(__file__)
# 拼接出 latest.json 的路徑
DATA_DIR = os.path.join(current_dir, 'pokemon_data')

with open(os.path.join(DATA_DIR, 'Basic_info.json' ), "r", encoding="utf-8") as f:
    new_pokemon_data = json.load(f)

with open(os.path.join(DATA_DIR, 'pokemon_moves.json'), "r", encoding="utf-8") as f:
    all_moves_data = json.load(f)

with open(os.path.join(DATA_DIR, 'pokemon_abilities.json'), "r", encoding="utf-8") as f:
    all_abilities_data = json.load(f)

class BasicInfoSchema(BaseModel):
    """查詢基本資訊"""
    identifier: str = Field(
        description="寶可夢的編號 / 中文名 / 英文名 / 日文名。例如 '1001'、'古簡蝸'、'Wo-Chien'、'チオンジェン'。"
    )

class MovesByLevelSchema(BaseModel):
    """查詢隨著等級升級可學到的所有招式列表，也可指定等級查詢特定等級可學會的招式"""
    identifier: str = Field(
        description="寶可夢的編號 / 中文名 / 英文名 / 日文名。例如 '1001'、'古簡蝸'、'Wo-Chien'、'チオンジェン'。"
    )
    level: Optional[str] = Field(
        default=None,
        description="寶可夢可學習招式的等級。例如 '50'。若不指定，則回傳所有可學習的招式。"
    )

class LearnerMovesSchema(BaseModel):
    """查詢可使用招式學習器學到的所有招式列表"""
    identifier: str = Field(
        description="寶可夢的編號 / 中文名 / 英文名 / 日文名。例如 '1001'、'古簡蝸'、'Wo-Chien'、'チオンジェン'。"
    )

class FilterMovesSchema(BaseModel):
    """篩選招式列表"""
    attribute: Optional[str] = Field(
        default=None,
        description="招式屬性(如 '一般','格鬥','火','水'...)，若不提供則不以此條件過濾"
    )
    category: Optional[str] = Field(
        default=None,
        description="招式分類(如 '物理','特殊','變化'...)，若不提供則不以此條件過濾"
    )
    power: Optional[str] = Field(
        default=None,
        description="招式威力(如 '40','50','120'...)，若不提供則不以此條件過濾"
    )
class MoveDetailSchema(BaseModel):
    move_name: str = Field(description="寶可夢招式名稱(中/日/英)")

class AbilityDetailSchema(BaseModel):
    ability_name: str = Field(description="寶可夢特性名稱(中/日/英)")

class GetBasicInfoTool(BaseTool):
    name: str = "GetBasicInfoTool"
    description: str = (
        "根據寶可夢的編號 / 中文名 / 英文名 / 日文名，"
        "回傳寶可夢基本資訊，包括基本描述、屬性、分類、身高、體重、特性、進化資訊(但不包含招式與可學習招式)。"
        "如果找不到符合的寶可夢，會回傳錯誤提示。"
        "適用於想要了解寶可夢基本數據，而不需要招式資訊時。"
    )
    args_schema: Type[BasicInfoSchema] = BasicInfoSchema

    def _run(
        self,
        identifier: str,
        run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> Dict[str, Any]:
        """同步版本：直接調用 get_basic_info(identifier)。"""
        result = get_basic_info(identifier)
        # 確保返回的是 dict
        if not isinstance(result, dict):
            return {"error": "get_basic_info 回傳格式非 dict"}
        return result

    async def _arun(
        self,
        identifier: str,
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None
    ) -> Dict[str, Any]:
        """非同步版本：可視需要實作，同樣調用 get_basic_info(identifier)。"""
        # 若你的 get_basic_info 是純同步函式，這裡直接在事件迴圈中執行即可
        return self._run(identifier)
    
class GetLevelMovesTool(BaseTool):
    name: str = "GetLevelMovesTool"
    description: str = (
        "根據寶可夢的編號 / 中文名 / 英文名 / 日文名 和 (選填)的等級，"
        "回傳隨著等級提升可學習到的所有招式清單。"
        "若不指定等級，則回傳該寶可夢所有招式。"
        "若指定等級但該寶可夢沒在此等級學到招式，回傳錯誤訊息。"
        "適用於想知道寶可夢升到某等級時能學哪些招式，或所有招式清單。"
    )
    args_schema: Type[MovesByLevelSchema] = MovesByLevelSchema
    def _run(
        self,
        identifier: str,
        level: Optional[str] = None,
        run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> Dict[str, Any]:
        """同步版本：呼叫 get_moves_by_level。"""
        result = get_moves_by_level(identifier, level)
        # 若回傳的是 list 或 dict，都可以統一包成 dict 作為Tool的最終輸出
        if isinstance(result, list):
            return {"moves": result}
        elif isinstance(result, dict):
            # 假設裡面可能是 {"error": "..."}
            return result
        else:
            return {"error": "get_moves_by_level 回傳未知格式"}

    async def _arun(
        self,
        identifier: str,
        level: Optional[str] = None,
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None
    ) -> Dict[str, Any]:
        """非同步版本，可視需要實作。"""
        return self._run(identifier, level)
    
class GetLearnerMovesTool(BaseTool):
    name: str = "GetLearnerMovesTool"
    description: str = (
        "根據寶可夢的編號 / 中文名 / 英文名 / 日文名，"
        "回傳該寶可夢能用招式學習器(TMs)學到的招式；\n"
        "若該寶可夢沒有可學習招式機或找不到寶可夢 => {'error': '...'}。\n"
        "適用於想知道哪些招式可以用招式機來學。"
    )
    args_schema: Type[LearnerMovesSchema] = LearnerMovesSchema

    def _run(
        self,
        identifier: str,
        run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> Dict[str, Any]:
        """同步版本：呼叫 get_learner_moves。"""
        result = get_learner_moves(identifier)
        # 同樣若是 list 就轉成 { "learner_moves": [...] }
        if isinstance(result, list):
            return {"learner_moves": result}
        elif isinstance(result, dict):
            # 可能是 {"error": "..."}
            return result
        else:
            return {"error": "get_learner_moves 回傳未知格式"}

    async def _arun(
        self,
        identifier: str,
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None
    ) -> Dict[str, Any]:
        """非同步版本，可視需要實作。"""
        return self._run(identifier)
   

class GetAbilityDetailTool(BaseTool):
    name: str = "GetAbilityDetailTool"
    description: str = (
        "輸入特性名稱(ability_name)，可為中/日/英文名(如'惡臭','あくしゅう','Stench')。\n"
        "若找到則回傳特性詳細資料，"
        "若找不到則回傳 {'error': '...'}。\n"
        "適用於想了解該特性的功能說明、或有多少寶可夢擁有此特性。"
    )
    args_schema: Type[AbilityDetailSchema] = AbilityDetailSchema
    def _run(self, ability_name: str, run_manager=None) -> Dict[str, Any]:
        result = get_ability_detail(ability_name)
        return result

    async def _arun(self, ability_name: str, run_manager=None) -> Dict[str, Any]:
        return self._run(ability_name, run_manager)



class GetMoveDetailTool(BaseTool):
    name: str = "GetMoveDetailTool"
    description: str = (
        "輸入招式名稱(move_name)，可為中/日/英文名 (例如 '拍擊','はたく','Pound')。\n"
        "若找到，回傳該招式完整資料(屬性, 威力, 命中等)；\n"
        "若找不到，回傳 {'error': '...'}。\n"
        "適用於想了解某個招式的屬性、分類、威力、說明等詳細資訊時。"
    )
    args_schema: Type[ MoveDetailSchema] =  MoveDetailSchema
    def _run(self, move_name: str, run_manager=None) -> Dict[str, Any]:
        result = get_move_detail_by_name(move_name)
        return result

    async def _arun(self, move_name: str, run_manager=None) -> Dict[str, Any]:
        return self._run(move_name, run_manager)

class FilterMovesTool(BaseTool):
    name: str = "FilterMovesTool"
    description: str = (
        "【依多條件篩選招式列表】\n"
        "可輸入以下可選參數：\n"
        " - attribute: 屬性(如'一般','火','水','草'...)\n"
        " - category: 分類(如'物理','特殊','變化')\n"
        " - power: 威力(如'40','50','120'...)\n\n"
        "若三個都沒提供 => 回傳 {'error': '請至少指定條件'}\n"
        "若篩完沒結果 => 回傳 {'error': '沒有符合條件的招式'}\n"
        "否則 => 回傳 {'moves': [...]}。\n"
        "適用於想透過屬性/分類/威力篩選出招式清單，例如找'一般屬性物理招式'或'威力=120的變化招式'等。"
    )
    args_schema: Type[FilterMovesSchema] = FilterMovesSchema

    def _run(
        self,
        attribute: Optional[str] = None,
        category: Optional[str] = None,
        power: Optional[str] = None,
        run_manager: Optional[CallbackManagerForToolRun] = None
    ) -> Dict[str, Any]:
        # filter_moves 現在直接回傳 dict (可能是 {"error": "..."} 或 {"moves": ...})
        result = filter_moves(attribute, category, power)
        return result  # 直接回傳即可

    async def _arun(
        self,
        attribute: Optional[str] = None,
        category: Optional[str] = None,
        power: Optional[str] = None,
        run_manager: Optional[AsyncCallbackManagerForToolRun] = None
    ) -> Dict[str, Any]:
        return self._run(attribute, category, power)

    
def get_basic_info(identifier: str) -> dict:
    """
    根據寶可夢的編號 / 中文名 / 英文名，回傳基本資訊 (排除 moves, learners).
    如果找不到，回傳空字典 {}.
    """
    # 正規化一下輸入，方便比對
    id_lower = identifier.strip().lower()
    
    for pokemon in new_pokemon_data:
        # 先把我們可用來比對的幾個欄位都 lowercase
        number_lower = pokemon['編號'].strip().lower()
        chinese_lower = pokemon['中文名子'].strip().lower()
        english_lower = pokemon['英文名子'].strip().lower()
        japanese_lower = pokemon['日文名子'].strip().lower()
        
        # 如果 match 到就做後續處理
        if id_lower in [number_lower, chinese_lower, english_lower, japanese_lower]:
            # 複製整筆資料
            basic_info = dict(pokemon)
            # 移除 moves & learners
            basic_info.pop('招式', None)
            basic_info.pop('可學習招式機', None)
            return basic_info
    
    # 如果都沒 match 到就回傳空
    return {"error": f"找不到符合 '{identifier}' 的寶可夢"}

def get_moves_by_level(identifier: str, level: str = None) -> list:
    """
    根據寶可夢的編號 / 中文名 / 英文名 以及等級，回傳可學習的招式清單。
    - 若只輸入 identifier (不帶 level)，則回傳所有的招式。
    - 若有指定 level，則只回傳符合該等級的招式，沒有則回傳空清單或提示。
    """
    id_lower = identifier.strip().lower()
    
    for pokemon in new_pokemon_data:
        number_lower = pokemon['編號'].strip().lower()
        chinese_lower = pokemon['中文名子'].strip().lower()
        english_lower = pokemon['英文名子'].strip().lower()
        japanese_lower = pokemon['日文名子'].strip().lower()
        
        if id_lower in [number_lower, chinese_lower, english_lower, japanese_lower]:
            # 如果沒指定等級，就回傳全部
            if level is None:
                return pokemon['招式']
            
            # 如果指定了等級，就過濾
            matched_moves = []
            for move in pokemon['招式']:
                if move.get('學習等級') == str(level):
                    matched_moves.append(move)

            if not matched_moves:
                return {"error":f"{pokemon['中文名子']} 在 {level} 級時沒有可學習的招式"}
            
            return matched_moves  # 可能是空 list，依需求自行處理
        
    return {"error":f"找不到符合 '{identifier}' 的寶可夢"}  

def get_learner_moves(identifier: str) -> list:
    """
    根據寶可夢的編號 / 中文名 / 英文名，回傳可使用招式學習器學到的招式清單。
    如果找不到或沒有任何招式，就回傳空清單。
    """
    id_lower = identifier.strip().lower()
    
    for pokemon in new_pokemon_data:
        number_lower = pokemon['編號'].strip().lower()
        chinese_lower = pokemon['中文名子'].strip().lower()
        english_lower = pokemon['英文名子'].strip().lower()
        japanese_lower = pokemon['日文名子'].strip().lower()
        
        if id_lower in [number_lower, chinese_lower, english_lower, japanese_lower]:
            moves = pokemon.get('可學習招式機', [])
            if not moves:
                return {"error": f"{pokemon['中文名子']} 沒有可學習的招式機招式"}
            return moves
    
    return {"error":f"找不到符合 '{identifier}' 的寶可夢"}  


from typing import Optional, List, Dict, Any


def get_move_detail_by_name(move_name: str) -> dict:
    """根據招式的中/日/英文名稱，回傳該招式的詳細資料。"""
    move_name_lower = move_name.strip().lower()
    for move in all_moves_data:
        c_lower = move["中文名子"].lower()
        j_lower = move["日文名子"].lower()
        e_lower = move["英文名子"].lower()

        if move_name_lower in [c_lower, j_lower, e_lower]:
            # 找到匹配的招式
            return move
    
    return {"error": f"找不到符合『{move_name}』的招式"}



def filter_moves(
    attribute: Optional[str] = None,
    category: Optional[str] = None,
    power: Optional[str] = None
) -> Dict[str, Any]:
    """
    根據屬性 (attribute)、分類 (category)、威力 (power) 依序篩選符合的招式列表。
    - 若三個參數都沒帶，則回傳 {"error": "..."}，不顯示全部招式。
    - 若篩選結果為空，則回傳 {"error": "..."}。
    - 成功篩選則回傳 {"moves": [...]}。
    """
    # 1) 檢查是否所有參數都沒給
    if not attribute and not category and not power:
        return {"error": "請至少指定屬性/分類/威力中的一項作為篩選條件。"}
    
    # 2) 從所有招式開始
    results = all_moves_data

    # 3) 若有屬性 => 先依屬性篩選
    if attribute:
        tmp = []
        for move in results:
            if move["屬性"] == attribute:
                tmp.append(move)
        results = tmp

    # 4) 若有分類 => 再依分類篩選
    if category:
        tmp = []
        for move in results:
            if move["分類"] == category:
                tmp.append(move)
        results = tmp

    # 5) 若有威力 => 最後依威力篩選
    if power:
        tmp = []
        for move in results:
            if move["威力"] == power:
                tmp.append(move)
        results = tmp

    # 6) 如果最後結果是空，回傳 error
    if not results:
        return {"error": "沒有符合條件的招式"}

    # 7) 否則回傳 moves
    return {"moves": results}


def get_ability_detail(ability_name: str) -> dict:
    """根據特性的中/日/英文名稱，回傳該特性的詳細資料。"""
    ab_name_lower = ability_name.strip().lower()
    for ability in all_abilities_data:
        c_lower = ability["中文名子"].lower()
        j_lower = ability["日文名子"].lower()
        e_lower = ability["英文名子"].lower()
        
        if ab_name_lower in [c_lower, j_lower, e_lower]:
            return ability
    
    return {"error": f"找不到符合『{ability_name}』的特性"}


if __name__ == "__main__":

    # 建立工具
    move_detail_tool = GetMoveDetailTool()
    filter_moves_tool = FilterMovesTool()
    ability_detail_tool = GetAbilityDetailTool()
    basic_info_tool = GetBasicInfoTool()
    moves_tool = GetLevelMovesTool()
    learner_tool = GetLearnerMovesTool()

    # 1. 測試 BasicInfoTool
    print("=== 測試 GetBasicInfoTool ===")
    result = basic_info_tool._run(identifier="古簡蝸")
    print(result)

    # 2. 測試 GetLevelMovesTool (不指定等級)
    print("=== 測試 GetLevelMovesTool (all moves) ===")
    result = moves_tool._run(identifier="古簡蝸")
    print(result)

    # 3. 測試 GetLevelMovesTool (指定等級 50)
    print("=== 測試 GetLevelMovesTool (level=50) ===")
    result = moves_tool._run(identifier="古簡蝸", level="50")
    print(result)

    # 4. 測試 GetLearnerMovesTool
    print("=== 測試 GetLearnerMovesTool ===")
    result = learner_tool._run(identifier="古簡蝸")
    print(result)

    # 測試4：篩選招式(都不填)
    print("=== 測試 FilterMovesTool (都不填) ===")
    r1 = filter_moves_tool._run()
    print(r1)  # => {"error": "請至少指定屬性/分類/威力中的一項作為篩選條件。"}

    # 測試5：篩選招式(只有屬性='一般')
    # print("\n=== 測試 FilterMovesTool (attribute='一般') ===")
    # r2 = filter_moves_tool._run(attribute='一般')
    # print(r2)  # => 可能是 {"moves": [...]} 或 {"error": "..."} (若真的沒有符合)

    # 測試6：招式名稱查詢(拍擊)
    print("\n=== 測試 GetMoveDetailTool (move_name='拍擊') ===")
    r3 = move_detail_tool._run(move_name="拍擊")
    print(r3)  # => 找得到則回傳完整資料，找不到則 {"error": "..."}

    # 測試7：特性名稱查詢(惡臭)
    print("\n=== 測試 GetAbilityDetailTool (ability_name='惡臭') ===")
    r4 = ability_detail_tool._run(ability_name="惡臭")
    print(r4)  # => 找得到則回傳完整資料，否則 {"error": "..."}


