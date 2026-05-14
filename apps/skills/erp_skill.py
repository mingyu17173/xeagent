from typing import Optional, Type
from pydantic import BaseModel, Field
from apps.skills.base import BaseSkill
from apps.skills.registry import SkillRegistry


# 假设存在一个异步 ERP 客户端
# from app.services.erp_client import erp_client

class ErpQueryArgs(BaseModel):
    """ERP 查询技能的参数定义"""
    order_id: Optional[str] = Field(None, description="订单ID，如果查询订单状态则必填")
    product_code: Optional[str] = Field(None, description="产品编码，如果查询库存则必填")
    query_type: str = Field(..., description="查询类型: 'order_status' 或 'inventory'")


@SkillRegistry.register
class ErpSkill(BaseSkill):
    """
    ERP 系统交互技能。
    用于查询订单状态或产品库存信息。
    """
    name: str = "erp_query_tool"
    description: str = (
        "当用户需要查询公司内部 ERP 系统中的订单状态、物流信息或产品库存时使用。"
        "输入参数包括 query_type (order_status/inventory) 以及对应的 ID 或编码。"
    )
    args_schema: Type[BaseModel] = ErpQueryArgs

    async def execute_skill(self, order_id: Optional[str] = None, product_code: Optional[str] = None,
                            query_type: str = "") -> dict:
        """
        执行具体的 ERP 查询逻辑。
        """
        # 模拟异步 ERP 调用
        # if query_type == "order_status":
        #     data = await erp_client.get_order_status(order_id)
        # elif query_type == "inventory":
        #     data = await erp_client.get_inventory(product_code)

        # 模拟返回数据
        if query_type == "order_status":
            if not order_id:
                return {"error": "Missing order_id for order status query"}
            return {"status": "success", "data": {"order_id": order_id, "status": "Shipped", "eta": "2026-05-15"}}

        elif query_type == "inventory":
            if not product_code:
                return {"error": "Missing product_code for inventory query"}
            return {"status": "success", "data": {"product_code": product_code, "stock": 150, "warehouse": "WH-A"}}

        else:
            return {"error": f"Unsupported query type: {query_type}"}


# 测试代码
if __name__ == "__main__":
    import asyncio


    async def test():
        skill = ErpSkill()
        print(f"Skill Name: {skill.name}")
        print(f"Description: {skill.description}")
        result = await skill.ainvoke({"query_type": "order_status", "order_id": "ORD-12345"})
        print(f"Result: {result}")


    asyncio.run(test())
