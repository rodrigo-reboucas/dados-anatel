# Como o Brasil trocou o 2G pelo 4G?

Análise da telefonia móvel por DDD com dados públicos da Anatel (fev/2009 a jul/2021).

## Resultado

- Em fev/2009, **98,8%** dos acessos móveis eram 2G. Em jul/2021, o **4G chegou a 77,1%** e o 2G caiu para 10,8%.
- O número de linhas atingiu o pico de **284,2 milhões em mai/2015** e recuou: a média mensal caiu **18%** entre 2015 e 2019.
- **SP concentra 29,4%** dos acessos; SP, MG e RJ somam 47,0% do país (jul/2021).
- A adoção do 4G é parecida entre os estados (de 70,7% a 86,4%): a desigualdade está no volume de linhas, não na tecnologia.

**Recomendação:** para acompanhar o setor, olhe adesão a novas tecnologias, não volume total de linhas.

![Em 8 anos, o 4G saiu de 0% para 77% dos acessos](img/tecnologias.png)

## Demo

**Acesse: [dados-anatel.streamlit.app](https://dados-anatel.streamlit.app/)**

App em Streamlit e Plotly com:

- a evolução de 2G, 3G e 4G mês a mês, com os dois momentos em que a rede principal mudou;
- o mapa do 4G por UF, com slider de fev/2009 a jul/2021;
- a comparação de cada estado com o Brasil.

Para rodar na sua máquina:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Os números comparam fotos de um único mês (jul/2021 contra fev/2009). Os meses nunca são somados, porque `acessos` é estoque. O mapa usa um GeoJSON público do [click_that_hood](https://github.com/codeforgermany/click_that_hood) e precisa de internet.

## Perguntas

1. Como evoluiu o número total de linhas móveis?
2. Quais estados concentram mais acessos?
3. Quais tecnologias estão em declínio e quais dominam o mercado?
4. Há desigualdade regional no acesso à telefonia móvel?

## Dados

- **Fonte:** Anatel, via Base dos Dados (`br_anatel_telefonia_movel_ddd`)
- **Tamanho:** 55.043 registros mensais por UF, DDD, tecnologia e sinal
- **Período:** fev/2009 a jul/2021

## Caminho

1. **Entendimento da base:** colunas, período e categorias.
2. **Decisão importante:** `acessos` é estoque (linhas ativas no mês), não fluxo. Por isso não somo meses: comparo anos pela **média mensal** e momentos pelo **mesmo mês** (fev/2009, abr/2015, jul/2021). Somar os meses faria 2021, que só vai até julho, parecer cair pela metade.
3. **Análises:** evolução do total, participação por UF, mix de tecnologias e participação do 4G em cada UF.

## Limitações

- A base atribui os DDDs 47 e 49 (SC) ao PR a partir de jan/2019, e parte do DDD 61 (DF) a GO entre abr e out/2012. O notebook e o app corrigem a UF pelo DDD, que é estável na série. Cada DDD fica inteiro em uma UF, mesmo os que atendem municípios vizinhos de outro estado.
- A categoria M2M existe só de jun/2012 a dez/2018. Em jan/2019 ela some da base e o 2G salta de 10,8% para 15,1%: parte desse salto é mudança de classificação.
- A base termina em jul/2021: não inclui o 5G (lançado no Brasil em jul/2022) nem o desligamento do 2G/3G.
- Sem dados de população ou de usuários únicos, não dá para medir linhas por habitante nem separar pessoas de chips.

## Próximos passos

- Atualizar a série com os dados mais recentes da Anatel e incluir o 5G.
- Cruzar com a população do IBGE para medir acesso por habitante em cada UF.

## Como rodar

```bash
pip install -r requirements.txt matplotlib seaborn jupyter
jupyter notebook anatel-v3.ipynb
```

Coloque o arquivo `br_anatel_telefonia_movel_ddd.csv` na mesma pasta do notebook.

**Ferramentas:** Python, Pandas, Matplotlib, Seaborn, Streamlit, Plotly.
