import sys
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage, ToolMessage
from uuid import uuid4
from data_utils import BASE
from viz import make_dashboard

SYSTEM_PROMPT = """
Tu es un analyste des ventes de jeux vidéo.
Réponds en français, uniquement avec les résultats des outils.

OUTILS :
- describe_dataset : description des données.
- sales_by_group : classement par Genre, Platform ou Publisher.
- sales_by_year : ventes par année et année dominante.
- numeric_stats : statistiques des ventes.
- make_dashboard : génération du dashboard HTML.

REGIONS :
- Monde : Global_Sales
- Europe : EU_Sales
- Amérique du Nord : NA_Sales
- Japon : JP_Sales
- Autres régions : Other_Sales

REGLES OBLIGATOIRES :

1. Pour une question chiffrée, appelle les outils avant de répondre.

2. Pour une question sur le genre dominant, appelle sales_by_group.

3. Pour une question sur l'année dominante, appelle sales_by_year.

4. Si la question demande le genre ET l'année dominante,
   appelle les DEUX outils sales_by_group et sales_by_year.
   Attends les deux résultats avant de répondre.

5. Si l'utilisateur change de région, recommence toutes
   les analyses de la question précédente dans cette région.

Exemple :
Question : Quel est le genre dominant et l'année dominante ?
Appels :
sales_by_group(dimension="Genre", region="Global_Sales")
sales_by_year(region="Global_Sales")

Question suivante : Et en Europe ?
Appels :
sales_by_group(dimension="Genre", region="EU_Sales")
sales_by_year(region="EU_Sales")

6. Pour un dashboard, réalise les analyses nécessaires puis
   appelle make_dashboard et présente les résultats retournés.

7. Ne traduis pas les paramètres des outils.
   Ne fabrique aucun chiffre.
   Si un outil échoue, signale l'erreur ou corrige ses paramètres.

8. Les ventes sont en millions d'exemplaires.
   Year est l'année de sortie.
   Les prix et le chiffre d'affaires ne sont pas disponibles.
"""

memory = MemorySaver()


async def run_agent(question, thread_id):
    """Retourne la réponse et les outils réellement utilisés."""

    client = MultiServerMCPClient({
        "games": {
            "command": sys.executable,
            "args": [str(BASE / "mcp_videogames_server.py")],
            "transport": "stdio"
        }
    })

    tools = await client.get_tools()

    llm = ChatOpenAI(
        model="llama3.2",
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        temperature=0
    )

    agent = create_react_agent(
        llm,
        tools + [make_dashboard],
        prompt=SYSTEM_PROMPT,
        checkpointer=memory
    )

    config = {
        "configurable": {
            "thread_id": str(thread_id)
        },
        "recursion_limit": 20
    }

    message = HumanMessage(
        content=question,
        id=uuid4().hex
    )

    result = await agent.ainvoke(
        {"messages": [message]},
        config=config
    )

    steps = []
    active = False

    for msg in result["messages"]:

        if msg.id == message.id:
            active = True

        elif active and isinstance(msg, ToolMessage):
            steps.append({
                "tool": msg.name,
                "sortie": str(msg.content)
            })

    return result["messages"][-1].content, steps