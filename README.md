# Em 12 anos, o Brasil trocou de rede duas vezes

Do 2G para o 3G, e do 3G para o 4G: análise da telefonia móvel com dados públicos da Anatel, de fev/2009 a jul/2021.

**A pergunta:** como o Brasil migrou do 2G para o 4G, e onde essa migração foi desigual?

### ▶ [Veja a demo interativa: dados-anatel.streamlit.app](https://dados-anatel.streamlit.app/)

[![Áreas de 2G, 3G e 4G de 2009 a 2021: o 3G passa o 2G em ago/2014, o 4G passa o 3G em out/2017 e chega a 77,1% das linhas](img/trocas-de-rede.png)](https://dados-anatel.streamlit.app/)

| | fev/2009 | jul/2021 |
|---|---|---|
| **4G** | 0% | **77,1%** |
| **3G** | 1,2% | 12,2% |
| **2G** | 98,8% | 10,8% |

## O que os dados mostram

**1. A rede principal mudou duas vezes.** O 3G passou o 2G em ago/2014. Três anos depois, em out/2017, o 4G passou o 3G.

**2. O total de linhas parou de crescer, mas a rede melhorou.** O pico foi de 284,2 milhões de linhas em mai/2015. A média mensal caiu 18% entre 2015 e 2020, enquanto o 4G avançava.

**3. O 4G chegou ao país inteiro.** Em jul/2021, ia de 70,7% (SP) a 86,4% (RR). A desigualdade está no volume: SP, MG e RJ somam 47,0% das linhas.

![Mapa animado do 4G por estado, de jul/2013 a jul/2021: todos os estados passam de quase zero para mais de 70%](img/mapa-4g.gif)

**4. SP tem o maior volume e a menor fatia de 4G.** São 29,4% das linhas do país, mas 6,4 p.p. abaixo da média nacional de 4G. Uma hipótese, ainda não testada, é o peso de máquinas antigas em 2G, como maquininhas de cartão.

![Curva do 4G em SP abaixo da curva do Brasil: 70,7% contra 77,1% em jul/2021](img/estado-vs-brasil.png)

**Recomendação:** para acompanhar o setor, olhe a adesão a novas tecnologias, não o volume total de linhas.

## Decisões de análise

| Decisão | Por quê |
|---|---|
| Nunca somar meses | `acessos` é estoque: conta as linhas ativas no mês. Comparo fotos de um único mês ou médias mensais. Somar faria 2021, que só vai até julho, parecer cair pela metade. |
| Corrigir a UF pelo DDD | A base passa os DDDs 47 e 49 (SC) para o PR em jan/2019. Sem corrigir, SC "perderia" 44% das linhas desde 2009; com a correção, cresce 61%. O DDD 61 (DF) tem problema parecido em 2012. |
| Mostrar o M2M (linhas entre máquinas) à parte | A categoria só existe de jun/2012 a dez/2018. Quando ela some, o 2G salta de 10,8% para 15,1%: parte do salto é mudança de classificação. |
| Gráficos no estilo *Storytelling with Data* | Cinza para o contexto, azul para o ponto principal, conclusão no título e rótulo direto no lugar da legenda. |

## Limitações

- A base termina em jul/2021: não inclui o 5G (lançado no Brasil em jul/2022) nem o desligamento do 2G/3G.
- Sem dados de população ou de usuários únicos, não dá para medir linhas por habitante nem separar pessoas de chips.
- Cada DDD fica inteiro em uma UF, mesmo os que atendem municípios de um estado vizinho.

## Próximos passos

- Atualizar a série com os dados mais recentes da Anatel e incluir o 5G.
- Cruzar com a população do IBGE para medir acesso por habitante em cada UF.

## Como usei IA

- **O que a IA gerou (Claude Code):** o código do app, a versão final dos gráficos do notebook e o rascunho deste README. Ela também apontou o erro de UF nos DDDs 47 e 49 (SC) e 61 (DF) e escreveu a correção.
- **O que foi conferido e corrigido:** com execução assistida por IA, o notebook rodou do início ao fim e os números do texto foram comparados com o CSV. Daí saíram o ajuste da queda de linhas (o menor ano é 2020, não 2019) e o da UF desses DDDs. Nenhum número soma acessos de meses diferentes.
- **O que é meu:** a análise, com as perguntas, a leitura dos dados e as conclusões. Também são minhas a manchete, a definição do que o app mostra e a escolha do *Storytelling with Data*.

## Como rodar

```bash
# App
pip install -r requirements.txt
streamlit run app.py

# Notebook com a análise completa
pip install matplotlib seaborn jupyter
jupyter notebook anatel-v3.ipynb
```

**Dados:** Anatel, via Base dos Dados (`br_anatel_telefonia_movel_ddd`): 55.043 registros mensais por UF, DDD, tecnologia e sinal. O CSV está no repositório. O mapa usa um GeoJSON público do [click_that_hood](https://github.com/codeforgermany/click_that_hood) e precisa de internet.

**Ferramentas:** Python, Pandas, Plotly, Streamlit, Matplotlib, Seaborn.
