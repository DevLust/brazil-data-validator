# 🇧🇷 Brazil Data Validator API

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

API REST para validação de documentos brasileiros (CPF/CNPJ) e consulta de CEP. Perfeita para e-commerces internacionais que precisam validar dados de clientes brasileiros.

> **💡 Ideia de Negócio:** Os e-commerces internacionais que querem vender para o Brasil sofrem muito com nossos documentos (CPF, CNPJ, CEP). Uma API que resolva isso é venda certa! Qualquer sistema de cadastro precisa disso para não tomar golpe.

## 🚀 Características

- ✅ Validação de CPF usando algoritmo matemático oficial
- ✅ Validação de CNPJ usando algoritmo matemático oficial
- ✅ Consulta de CEP com informações completas do endereço
- 🚫 **Não requer banco de dados** - validação puramente matemática
- 📚 Documentação automática com Swagger/OpenAPI
- ⚡ API rápida e assíncrona com FastAPI

## 📋 Pré-requisitos

- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)

## 🔧 Instalação

1. Clone o repositório ou baixe os arquivos

2. Crie um ambiente virtual (recomendado):
```bash
python -m venv venv
```

3. Ative o ambiente virtual:
   - **Windows:**
     ```bash
     venv\Scripts\activate
     ```
   - **Linux/Mac:**
     ```bash
     source venv/bin/activate
     ```

4. Instale as dependências:
```bash
pip install -r requirements.txt
```

## 🏃 Como Executar

**Opção 1 - Usando o script run.py (Recomendado):**
```bash
python run.py
```

**Opção 2 - Usando main.py:**
```bash
python main.py
```

**Opção 3 - Usando uvicorn diretamente:**
```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Windows:** Se o comando `uvicorn` não for reconhecido, use `python -m uvicorn` ou o script `run.py`.

A API estará disponível em: `http://localhost:8000`

## 📖 Documentação Interativa

Após iniciar o servidor, acesse:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## 🔌 Endpoints da API

### 1. Validar CPF

**POST** `/api/v1/validate/cpf`

Valida um CPF usando o algoritmo matemático oficial brasileiro.

**Request Body:**
```json
{
  "cpf": "12345678909"
}
```

**Resposta de Sucesso:**
```json
{
  "valid": true,
  "document": "12345678909",
  "formatted": "123.456.789-09"
}
```

**Resposta de Erro:**
```json
{
  "valid": false,
  "document": "12345678900",
  "formatted": null
}
```

**Exemplo com cURL:**
```bash
curl -X POST "http://localhost:8000/api/v1/validate/cpf" \
  -H "Content-Type: application/json" \
  -d '{"cpf": "12345678909"}'
```

**Exemplo com Python:**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/v1/validate/cpf",
    json={"cpf": "12345678909"}
)
print(response.json())
```

### 2. Validar CNPJ

**POST** `/api/v1/validate/cnpj`

Valida um CNPJ usando o algoritmo matemático oficial brasileiro.

**Request Body:**
```json
{
  "cnpj": "11222333000181"
}
```

**Resposta de Sucesso:**
```json
{
  "valid": true,
  "document": "11222333000181",
  "formatted": "11.222.333/0001-81"
}
```

**Exemplo com cURL:**
```bash
curl -X POST "http://localhost:8000/api/v1/validate/cnpj" \
  -H "Content-Type: application/json" \
  -d '{"cnpj": "11222333000181"}'
```

### 3. Consultar CEP

**GET** `/api/v1/cep/{cep}`

Consulta informações de um CEP usando a API ViaCEP.

**Parâmetros:**
- `cep`: CEP a ser consultado (com ou sem formatação)

**Resposta de Sucesso:**
```json
{
  "cep": "01310-100",
  "logradouro": "Avenida Paulista",
  "complemento": "",
  "bairro": "Bela Vista",
  "localidade": "São Paulo",
  "uf": "SP",
  "ibge": "3550308",
  "gia": "1004",
  "ddd": "11",
  "siafi": "7107",
  "erro": null
}
```

**Exemplo com cURL:**
```bash
curl "http://localhost:8000/api/v1/cep/01310100"
```

**Exemplo com Python:**
```python
import requests

response = requests.get("http://localhost:8000/api/v1/cep/01310100")
print(response.json())
```

### 4. Health Check

**GET** `/health`

Verifica se a API está funcionando.

**Resposta:**
```json
{
  "status": "healthy"
}
```

## 💡 Exemplos de Uso

### Validação de CPF em um formulário de cadastro

```python
import requests

def validar_cpf_cliente(cpf):
    """Valida CPF antes de criar cadastro"""
    response = requests.post(
        "http://localhost:8000/api/v1/validate/cpf",
        json={"cpf": cpf}
    )
    data = response.json()
    
    if data["valid"]:
        print(f"CPF válido: {data['formatted']}")
        return True
    else:
        print("CPF inválido!")
        return False

# Uso
validar_cpf_cliente("12345678909")
```

### Consulta de CEP para preencher endereço

```python
import requests

def buscar_endereco_por_cep(cep):
    """Busca endereço completo pelo CEP"""
    response = requests.get(f"http://localhost:8000/api/v1/cep/{cep}")
    
    if response.status_code == 200:
        data = response.json()
        return {
            "rua": data["logradouro"],
            "bairro": data["bairro"],
            "cidade": data["localidade"],
            "estado": data["uf"]
        }
    return None

# Uso
endereco = buscar_endereco_por_cep("01310100")
print(endereco)
```

## 🛠️ Tecnologias Utilizadas

- **FastAPI**: Framework web moderno e rápido para Python
- **validate-docbr**: Biblioteca para validação de documentos brasileiros
- **httpx**: Cliente HTTP assíncrono para consulta de CEP
- **Pydantic**: Validação de dados e modelos
- **Uvicorn**: Servidor ASGI de alta performance

## 📝 Notas Importantes

- A validação de CPF/CNPJ é feita apenas pelo algoritmo matemático. **Não verifica se o documento existe na Receita Federal**.
- A consulta de CEP utiliza a API pública ViaCEP (https://viacep.com.br/).
- A API aceita documentos com ou sem formatação (pontos, traços, barras são removidos automaticamente).

## 🚀 Deploy em Produção

Para produção, recomenda-se:

1. Usar um servidor WSGI/ASGI como Gunicorn com Uvicorn workers
2. Configurar HTTPS
3. Implementar rate limiting
4. Adicionar autenticação se necessário
5. Configurar logging adequado

**Exemplo com Gunicorn:**
```bash
pip install gunicorn
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 📄 Licença

Este projeto está licenciado sob a [MIT License](LICENSE) - veja o arquivo LICENSE para detalhes.

## 🌟 Star History

Se este projeto foi útil para você, considere dar uma ⭐ no repositório!

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou pull requests.

## 📧 Suporte

Para dúvidas ou problemas, abra uma issue no repositório.
