"""
Brazil Data Validator API
API para validação de documentos brasileiros (CPF/CNPJ) e consulta de CEP
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
from validate_docbr import CPF, CNPJ
import httpx
from typing import Optional

app = FastAPI(
    title="Brazil Data Validator API",
    description="API para validação de documentos brasileiros (CPF/CNPJ) e consulta de CEP",
    version="1.0.0"
)

# Inicializar validadores
cpf_validator = CPF()
cnpj_validator = CNPJ()


# Modelos de requisição
class CPFRequest(BaseModel):
    cpf: str = Field(..., description="CPF a ser validado (com ou sem formatação)")

    @validator('cpf')
    def clean_cpf(cls, v):
        # Remove caracteres não numéricos
        return ''.join(filter(str.isdigit, v))


class CNPJRequest(BaseModel):
    cnpj: str = Field(..., description="CNPJ a ser validado (com ou sem formatação)")

    @validator('cnpj')
    def clean_cnpj(cls, v):
        # Remove caracteres não numéricos
        return ''.join(filter(str.isdigit, v))


class CEPRequest(BaseModel):
    cep: str = Field(..., description="CEP a ser consultado (com ou sem formatação)")

    @validator('cep')
    def clean_cep(cls, v):
        # Remove caracteres não numéricos
        cep_clean = ''.join(filter(str.isdigit, v))
        if len(cep_clean) != 8:
            raise ValueError("CEP deve conter 8 dígitos")
        return cep_clean


# Modelos de resposta
class ValidationResponse(BaseModel):
    valid: bool
    document: str
    formatted: Optional[str] = None


class CEPResponse(BaseModel):
    cep: str
    logradouro: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    localidade: str
    uf: str
    ibge: Optional[str] = None
    gia: Optional[str] = None
    ddd: Optional[str] = None
    siafi: Optional[str] = None
    erro: Optional[bool] = None


@app.get("/")
async def root():
    """Endpoint raiz com informações da API"""
    return {
        "message": "Brazil Data Validator API",
        "version": "1.0.0",
        "endpoints": {
            "validate_cpf": "/api/v1/validate/cpf",
            "validate_cnpj": "/api/v1/validate/cnpj",
            "consult_cep": "/api/v1/cep/{cep}",
            "docs": "/docs"
        }
    }


@app.post("/api/v1/validate/cpf", response_model=ValidationResponse)
async def validate_cpf(request: CPFRequest):
    """
    Valida um CPF usando o algoritmo matemático oficial brasileiro.
    
    - **cpf**: CPF a ser validado (aceita com ou sem formatação)
    
    Retorna se o CPF é válido ou não baseado no algoritmo de validação.
    """
    cpf_clean = request.cpf
    
    if len(cpf_clean) != 11:
        raise HTTPException(
            status_code=400,
            detail="CPF deve conter 11 dígitos"
        )
    
    is_valid = cpf_validator.validate(cpf_clean)
    formatted_cpf = cpf_validator.mask(cpf_clean) if is_valid else None
    
    return ValidationResponse(
        valid=is_valid,
        document=cpf_clean,
        formatted=formatted_cpf
    )


@app.post("/api/v1/validate/cnpj", response_model=ValidationResponse)
async def validate_cnpj(request: CNPJRequest):
    """
    Valida um CNPJ usando o algoritmo matemático oficial brasileiro.
    
    - **cnpj**: CNPJ a ser validado (aceita com ou sem formatação)
    
    Retorna se o CNPJ é válido ou não baseado no algoritmo de validação.
    """
    cnpj_clean = request.cnpj
    
    if len(cnpj_clean) != 14:
        raise HTTPException(
            status_code=400,
            detail="CNPJ deve conter 14 dígitos"
        )
    
    is_valid = cnpj_validator.validate(cnpj_clean)
    formatted_cnpj = cnpj_validator.mask(cnpj_clean) if is_valid else None
    
    return ValidationResponse(
        valid=is_valid,
        document=cnpj_clean,
        formatted=formatted_cnpj
    )


@app.get("/api/v1/cep/{cep}", response_model=CEPResponse)
async def consult_cep(cep: str):
    """
    Consulta informações de um CEP usando a API ViaCEP.
    
    - **cep**: CEP a ser consultado (aceita com ou sem formatação)
    
    Retorna informações completas do endereço associado ao CEP.
    """
    # Limpa o CEP
    cep_clean = ''.join(filter(str.isdigit, cep))
    
    if len(cep_clean) != 8:
        raise HTTPException(
            status_code=400,
            detail="CEP deve conter 8 dígitos"
        )
    
    # Formata CEP para a API ViaCEP (12345678 -> 12345-678)
    cep_formatted = f"{cep_clean[:5]}-{cep_clean[5:]}"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://viacep.com.br/ws/{cep_clean}/json/",
                timeout=10.0
            )
            response.raise_for_status()
            data = response.json()
            
            # Se retornar erro da API ViaCEP
            if "erro" in data and data["erro"]:
                raise HTTPException(
                    status_code=404,
                    detail="CEP não encontrado"
                )
            
            return CEPResponse(
                cep=cep_formatted,
                logradouro=data.get("logradouro"),
                complemento=data.get("complemento"),
                bairro=data.get("bairro"),
                localidade=data.get("localidade", ""),
                uf=data.get("uf", ""),
                ibge=data.get("ibge"),
                gia=data.get("gia"),
                ddd=data.get("ddd"),
                siafi=data.get("siafi"),
                erro=data.get("erro")
            )
    
    except httpx.HTTPError as e:
        raise HTTPException(
            status_code=503,
            detail=f"Erro ao consultar CEP: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Endpoint de health check"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
