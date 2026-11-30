import math
import random

from pcv.base import avaliar_rota, carregar, carregar_cidades


TOTAL_PREFEITURAS = 15
FORMIGAS_POR_EPOCA = 15
EPOCAS = 5
PESO_DO_FEROMONIO = 1.0
PESO_DA_DISTANCIA = 2.0
TAXA_DE_EVAPORACAO = 0.5
FATOR_DE_DEPOSITO = 1.0
FEROMONIO_INICIAL = 1.0
SEMENTE_DO_SORTEIO = 30

ROTA_REFERENCIA = [1, 3, 8, 12, 15, 14, 13, 10, 11, 9, 5, 7, 2, 6, 4, 1]


def prox_cidade(atual, candidatas, distancias, feromonios, sorteio):
    """Sorteia uma cidade ainda não visitada com base no peso dos caminhos."""
    pesos = []
    for candidata in candidatas:
        trilha = feromonios[atual][candidata]
        proximidade = 1 / distancias[atual][candidata]
        peso = trilha ** PESO_DO_FEROMONIO * proximidade ** PESO_DA_DISTANCIA
        pesos.append(peso)
    return sorteio.choices(candidatas, weights=pesos)[0]


def montar_rota(distancias, feromonios, sorteio):
    """Visita cada cidade uma vez e retorna à cidade inicial."""
    inicio = sorteio.randrange(len(distancias))
    rota = [inicio]
    candidatas = list(range(len(distancias)))
    candidatas.remove(inicio)

    while candidatas:
        proxima = prox_cidade(rota[-1], candidatas,
                              distancias, feromonios, sorteio)
        rota.append(proxima)
        candidatas.remove(proxima)

    rota.append(inicio)
    return rota


def custos_tours(rotas, distancias):
    """Soma os trechos de cada rota, incluindo o retorno."""
    custos = []
    for rota in rotas:
        custo = math.fsum(distancias[origem][destino]
                          for origem, destino in zip(rota, rota[1:]))
        custos.append(custo)
    return custos


def atualiza_feromonio(feromonios, rotas, custos, melhor_rota):
    """Evapora o feromônio e reforça os trechos da melhor rota da época."""
    for origem, trilhas in enumerate(feromonios):
        for destino in range(len(trilhas)):
            if origem != destino:
                trilhas[destino] *= 1 - TAXA_DE_EVAPORACAO

    melhores_trechos = set(zip(melhor_rota, melhor_rota[1:]))
    for rota, custo in zip(rotas, custos):
        deposito = FATOR_DE_DEPOSITO / custo
        for origem, destino in zip(rota, rota[1:]):
            if (origem, destino) in melhores_trechos or (destino, origem) in melhores_trechos:
                feromonios[origem][destino] += deposito
                feromonios[destino][origem] += deposito


def rota_com_ids(rota):
    """Converte os índices para IDs e apresenta o ciclo a partir de Atenas."""
    ciclo = rota[:-1]
    atenas = ciclo.index(0)
    ciclo = ciclo[atenas:] + ciclo[:atenas]
    if ciclo[1] > ciclo[-1]:
        ciclo = [ciclo[0]] + ciclo[:0:-1]
    return [cidade + 1 for cidade in ciclo] + [1]


def mostrar_resultado(ids, municipios, distancia, referencia, epoca, formiga):
    diferenca = 100 * (distancia - referencia) / referencia
    mesma_rota = 'sim' if ids == ROTA_REFERENCIA else 'não'

    print('\nMELHOR ROTA DA EXECUÇÃO')
    print(f'Distância: {distancia:.9f} km')
    print(f'Encontrada na época {epoca}, pela formiga {formiga}.')
    print(f'Referência: {referencia:.9f} km | Diferença: {diferenca:.6f}%')
    print(f'Mesma rota da referência: {mesma_rota}')

    print('\nVisita   ID  Município')
    for ordem, cidade in enumerate(ids, start=1):
        municipio = municipios[cidade]
        if ordem == 1:
            municipio += ' (partida)'
        elif ordem == len(ids):
            municipio += ' (retorno)'
        print(f'{ordem:>6}  {cidade:>3}  {municipio}')

    print('\nRota por IDs:', ' -> '.join(map(str, ids)))


def main():
    distancias, _ = carregar(TOTAL_PREFEITURAS)
    feromonios = [[FEROMONIO_INICIAL] * TOTAL_PREFEITURAS for _ in distancias]
    sorteio = random.Random(SEMENTE_DO_SORTEIO)
    melhor_rota = []
    melhor_custo = math.inf
    melhor_epoca = 0
    melhor_formiga = 0

    print(
        f'{TOTAL_PREFEITURAS} prefeituras --- {FORMIGAS_POR_EPOCA} formigas por época --- '
        f'{EPOCAS} épocas --- semente do sorteio {SEMENTE_DO_SORTEIO}'
    )
    print('   Época   Formiga  Melhor época (km)  Melhor geral (km)', flush=True)

    for epoca in range(1, EPOCAS + 1):
        rotas = [montar_rota(distancias, feromonios, sorteio)
                 for _ in range(FORMIGAS_POR_EPOCA)]
        custos = custos_tours(rotas, distancias)
        custo_da_epoca = min(custos)
        melhor_agente = custos.index(custo_da_epoca)
        rota_da_epoca = rotas[melhor_agente]

        novo_recorde = custo_da_epoca < melhor_custo
        if novo_recorde:
            melhor_custo = custo_da_epoca
            melhor_rota = rota_da_epoca
            melhor_epoca = epoca
            melhor_formiga = melhor_agente + 1

        destaque = '  <- novo recorde' if novo_recorde else ''
        print(
            f'{epoca:>4}/{EPOCAS:<4}  {melhor_agente + 1:>7}  '
            f'{custo_da_epoca:>16.6f}  {melhor_custo:>16.6f}{destaque}',
            flush=True,
        )
        atualiza_feromonio(feromonios, rotas, custos, rota_da_epoca)

    ids = rota_com_ids(melhor_rota)
    municipios = {cidade['id']: cidade['municipio']
                  for cidade in carregar_cidades()}
    distancia = avaliar_rota(distancias, ids)
    referencia = avaliar_rota(distancias, ROTA_REFERENCIA)
    mostrar_resultado(ids, municipios, distancia, referencia,
                      melhor_epoca, melhor_formiga)


if __name__ == '__main__':
    main()
