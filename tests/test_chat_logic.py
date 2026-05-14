import sys
import asyncio

sys.stdout.reconfigure(encoding='utf-8')

print("模拟聊天接口逻辑...", flush=True)

async def test_chat_logic():
    try:
        print("1. 导入依赖...", flush=True)
        from apps.core.graph import AgentGraph
        from apps.skills.registry import SkillRegistry
        from apps.utils.config import settings
        from apps.services.memory_store import MemoryStore
        from langchain_openai import ChatOpenAI
        from langchain_core.messages import HumanMessage
        
        print("2. 导入技能...", flush=True)
        from apps.skills.calendar_skill import CalendarQuerySkill, CalendarCreateSkill
        from apps.skills.email_skill import EmailSendSkill, EmailReadSkill
        from apps.skills.erp_skill import ErpSkill
        from apps.skills.document_skill import DocumentGenerateSkill, DocumentEditSkill, DocumentSearchSkill
        from apps.skills.meeting_skill import MeetingScheduleSkill, MeetingNotesSkill, TaskTrackSkill
        
        print("3. 创建LLM...", flush=True)
        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )
        
        print("4. 获取工具...", flush=True)
        tools = SkillRegistry.get_all_tools()
        print(f"   工具数量: {len(tools)}", flush=True)
        
        print("5. 创建AgentGraph...", flush=True)
        memory_store = MemoryStore()
        graph = AgentGraph(llm=llm, tools=tools, memory_store=memory_store)
        
        print("6. 构建输入数据...", flush=True)
        input_data = {
            "messages": [HumanMessage(content="你好")],
            "session_id": "test-chat-logic"
        }
        
        print("7. 调用ainvoke...", flush=True)
        result = await graph.ainvoke(input_data)
        
        print("8. 处理结果...", flush=True)
        if result.get("messages"):
            last_message = result["messages"][-1]
            if hasattr(last_message, "content"):
                print(f"   响应: {last_message.content[:100]}", flush=True)
        
        print("\n成功!", flush=True)
        return True
        
    except Exception as e:
        print(f"\n失败: {e}", flush=True)
        import traceback
        traceback.print_exc(file=sys.stdout)
        return False

result = asyncio.run(test_chat_logic())
sys.exit(0 if result else 1)
