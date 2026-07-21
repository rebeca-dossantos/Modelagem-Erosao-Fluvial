# Modelagem de Redes de Drenagem e Erosão Fluvial

Simulação computacional em Python baseada em **Autômatos Celulares (AC)** e **Sistemas Baseados em Agentes (SBA)** para modelagem da morfogênese de bacias hidrográficas, escavação de vales e transporte de sedimentos em terrenos sintéticos.

---

## 📌 Sobre o Projeto

Este repositório contém o código-fonte (`main.py`) referente ao trabalho **"Modelagem de Redes de Drenagem e Erosão Fluvial via Autômatos Celulares e Agentes Baseados em Partículas"**.

O modelo simula a interação iterativa de gotas de água (agentes discretos) descendo por uma grade topográfica 2D inicializada com ruído gaussiano multiescala. A dinâmica considera vetores de declive, inércia, velocidade, capacidade de carga e um protocolo de **espalhamento bilinear de massa** que garante a estabilidade física e previne instabilidades numéricas.

---

## ✨ Destaques da Implementação

* **Topografia Sintética Multiescala:** Geração do relevo inicial combinando plano inclinado regional e ruídos gaussianos (macrorrelevo e microrrugosidade).
* **Cinemática com Inércia:** Atualização de trajetória por combinação vetorial entre o gradiente do terreno ($\nabla H$) e o vetor de momento prévio.
* **Interpolação e Distribuição Bilinear:** Cálculo de altitudes e gradientes em coordenadas contínuas e distribuição da massa erodida/depositada nos 4 nós vizinhos.
* **Painel de Análise Geomorfológica:** Visualização 2D da rede de canais dendríticos, perfil transversal 1D e curva cinética do transporte de sedimentos.

---

## 🛠️ Requisitos e Bibliotecas

O projeto foi desenvolvido em Python 3.x e utiliza as seguintes bibliotecas:

* `numpy` — Processamento matricial de alta performance e cálculo vetorial.
* `matplotlib` — Visualização de dados e plotagem do painel de resultados gráficos.
* `scipy` (`scipy.ndimage.gaussian_filter`) — Aplicação do filtro de ruído gaussiano no relevo.

### Instalação das dependências

Caso ainda não as tenha instaladas, execute o comando no terminal:

```bash
pip install numpy matplotlib scipy
