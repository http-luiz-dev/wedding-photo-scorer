# Wedding Photo Scorer

Classificador de fotos de casamento que roda localmente, feito para dar pontos aos convidados que tirarem as melhores fotos da festa.

## A ideia

No casamento, os convidados usam um app para fotografar tudo e os melhores "fotógrafos" ganham uma recompensa. Para a disputa valer a pena, fotos aleatórias não podem contar: o que interessa são os noivos, o bolo, a decoração, a festa. Cada categoria tem um peso, e a pontuação de cada foto depende do que aparece nela.

A pergunta que deu origem ao projeto:

> Dá para fazer essa classificação de forma eficiente com um modelo on-premise?

**Dá.** O [SigLIP 2](https://huggingface.co/google/siglip2-base-patch16-224) compara a foto com descrições em texto (*zero-shot*), então não é preciso treinar nada: para criar uma categoria, basta escrever uma nova descrição. As fotos dos convidados também não precisam sair da sua máquina.

## Situação atual

- [x] Classificação de uma foto pela linha de comando (`main.py`)
- [ ] Pesos por categoria e cálculo dos pontos
- [ ] API para receber as fotos
- [ ] App dos convidados e ranking

## Como rodar

Requisitos: Python 3.13 e uma placa NVIDIA compatível com CUDA 12.8.

```powershell
git clone https://github.com/http-luiz-dev/wedding-photo-scorer.git
cd wedding-photo-scorer
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py caminho\da\foto.jpg
```

Na primeira execução, o modelo é baixado do Hugging Face (cerca de 1,5 GB). Depois disso, ele fica em cache.

Exemplo de saída para a foto de um bolo:

```text
0.1113  wedding cake
0.0005  wedding decoration with flowers
0.0000  bride and groom
...
```

As categorias ficam na lista `labels`, em `main.py`. As descrições estão em inglês.

## Desempenho

Medido em um notebook com RTX 3050 de 6 GB, em `float16`, uma foto por vez:

| Métrica | Resultado |
| --- | --- |
| Tempo por foto (mediana) | 31 ms |
| Tempo por foto (p95) | 50 ms |
| Pico de memória da GPU (PyTorch) | cerca de 750 MiB |
| Carregamento do modelo | cerca de 5 s |

Foram 100 classificações, repetindo 5 fotos pequenas. Fotos de celular em resolução original levam mais tempo para abrir. Como o `main.py` carrega o modelo a cada execução, a futura API deve mantê-lo em memória.

## Resultado nas fotos de teste

| Foto | Categoria em primeiro lugar | Score |
| --- | --- | --- |
| Bolo de casamento | `wedding cake` | 0.1113 |
| Casal em uma selfie | `lovers` | 0.0710 |
| Noivos | `bride and groom` | 0.0270 |
| Captura de tela | `screenshot` | 0.0080 |
| Carro | `car` | 0.0026 |

A categoria certa ficou em primeiro lugar nas cinco, mas a amostra é pequena demais para estimar a precisão.

## Pontuação (proposta)

Ainda não implementada. Os pesos são um ponto de partida:

| Categoria | Descrição usada no modelo | Peso |
| --- | --- | --- |
| Noivos | `bride and groom` | 10 |
| Bolo | `wedding cake` | 6 |
| Decoração | `wedding decoration with flowers` | 5 |
| Convidados na festa | `guests dancing at a party` | 4 |
| Fora do tema | `floor`, `screenshot`, `car` | 0 |

A foto recebe o peso da categoria em primeiro lugar, desde que o score passe do mínimo daquela categoria.

## Limitações

- **O score não é uma porcentagem.** Cada categoria é avaliada separadamente, os valores não somam 1 e podem ser baixos mesmo quando o modelo acerta. O mínimo de cada categoria precisa ser calibrado com fotos reais.
- **O modelo não sabe quem são os noivos.** `bride and groom` vale para qualquer casal vestido de noivos. Reconhecer um casal específico exige comparação de rostos.
- **Conteúdo não é qualidade.** O modelo diz o que aparece na foto, não se ela está nítida ou bonita.
- **Fotos repetidas** precisam ser filtradas, para ninguém pontuar várias vezes com a mesma cena.

## Privacidade

As fotos de teste e dos convidados não são versionadas: o `.gitignore` exclui as imagens da raiz e as pastas `dataset/`, `fotos/`, `referencias/` e `uploads/`.
