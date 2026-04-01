import json
import os
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.output_parsers import PydanticOutputParser
from backend.models.mr_model import AIAnalysisResult, MergeRequestPayload

# Configurações globais
# Se não houver chave no env, o Langchain lançará erro ao instanciar ChatOpenAI em run_analysis
# Recomendado rodar a app via: os.environ["OPENAI_API_KEY"] = "sua-chave"
llm = ChatOpenAI(temperature=0, model_name="gpt-4o")

def load_rules():
    with open("backend/config/rules.json", "r") as f:
        return json.load(f)

def run_analysis(payload: MergeRequestPayload) -> AIAnalysisResult:
    rules = load_rules()
    
    # Prepara o diff consolidado
    diff_text = ""
    for file in payload.changed_files:
        diff_text += f"\n--- {file.filename} ({file.status}) ---\n"
        diff_text += f"{file.patch}\n"

    # Preparar o parser de output Pydantic
    parser = PydanticOutputParser(pydantic_object=AIAnalysisResult)
    
    prompt = PromptTemplate(
        template="""Você é um revisor de código sênior de extrema capacidade, focado em segurança, arquitetura limpa e regras de negócio.
        
Seu trabalho é avaliar as alterações do Merge Request com base nas regras fornecidas e retornar um JSON com um score de 0 a 100.
Um score abaixo de 50 significa que a alteração tem falhas graves (ex: segurança, quebra de contratos sensíveis). Acima de 50 significa aprovação.

Regras Sensíveis da Empresa e Padrões de Projeto:
{rules}

## Alterações de Código:
{diff}

{format_instructions}""",
        input_variables=["rules", "diff"],
        partial_variables={"format_instructions": parser.get_format_instructions()},
    )

    chain = prompt | llm | parser

    try:
        # A IA avalia e devolve o JSON estruturado diretamente mapeado para nosso Pydantic model
        result = chain.invoke({
            "rules": json.dumps(rules, indent=2),
            "diff": diff_text
        })
        return result
    except Exception as e:
        # Fallback de erro se a IA falhar no parser ou não tiver chave da API
        import logging
        logging.error(f"Erro no Langchain/OpenAI: {e}")
        return AIAnalysisResult(
            score=0,
            status="blocked",
            reasoning=f"Erro interno de integração com a IA: {str(e)}",
            feedback_points=[]
        )
