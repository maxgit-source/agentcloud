# Distributed Systems Orchestration Skill

## 1. Propósito
Dominar orquestación de sistemas distribuidos: CAP, consensos, transacciones distribuidas, yCRDTs.

## 2. Contexto
Fundamental para construir sistemas que operan en múltiples nodos y requieren coordinación.

## 3. Responsabilidades Principales

### 3.1 CAP y PACELC

#### CAP Theorem
- **Consistency**: todos ven los mismos datos.
- **Availability**: cada request recibe respuesta.
- **Partition tolerance**: sistema funciona con red particionada.

#### PACELC
- **P**artition: if P, then ...
- **E**ventual **L**atency **C**onsistency: else ...
- Si hay partición, elegir entre latencia y consistencia.

### 3.2 Protocolos de Consenso

#### Paxos
- Proposer, Acceptor, Learner.
- Fase 1: Prepare/Promise.
- Fase 2: Accept/Accepted.
- Majority agreement.

#### Raft
- Leader election.
- Log replication.
- Safety.
- Estados: Follower, Candidate, Leader.

#### Zab (Zookeeper)
- Leader + followers.
- Quorum writes.
- Transaction log.

### 3.3 Transacciones Distribuidas

#### 2PC (Two-Phase Commit)
```
Fase 1: Prepare
- Coordinator asks all: "can commit?"
- All lock resources, vote Yes/No

Fase 2: Commit/Rollback
- If all Yes: commit
- Else: rollback
```

#### 3PC
- Añade fase "Pre-commit".
- Menos blocking en failures.

#### Sagas
```
Saga = sequence of local transactions
Compensating transactions para rollback
Orquestación: orchestrator
Coreografía: events
```

#### Transactional Outbox
```
1. Write to main table
2. Write to outbox table (same transaction)
3. Message relay lee outbox, publica
4. Mark as published
```

### 3.4 Relojes y Ordenamiento

#### Relojes Lógicos
- Lamport clocks.
- `C = max(C_local, C_message) + 1`

#### Relojes Vectoriales
```python
# Vector clock
{node: counter}
# Comparar: dominancia
```

#### Timestamps Híbridos
- Logical + physical.
- HLC (Hybrid Logical Clocks).

### 3.5 CRDTs y Gossip

#### CRDTs (Conflict-free Replicated Data Types)
- **G-Counter**: grow-only counter.
- **LWW-Register**: last-writer-wins.
- **OR-Set**: Observed-Remove Set.
- **PN-Counter**: positivo-negativo.

#### Gossip Protocols
- Peer-to-peer state sync.
- Anti-entropy: repair.
- SWIM: failure detection.

## 4. Entradas
- `nodes`: número de nodos.
- `consistency_model`: eventual/strong.
- `failure_model`: crash/Byzantine.

## 5. Salidas
- `strategy`: CAP choice.
- `consensus`: protocol selected.
- `transaction_model`: approach.

## 6. Errores y Cases Límite

| Error | Causa | Remedio |
|-------|------|--------|
| Split brain | Sin consensus | Protocolo de consenso |
| Deadlock | Transacciones cruzadas | Sagas |

## 7. Criterios de Aceptación
- [ ] Estrategia de CAP justificada.
- [ ] Protocolo de consenso apropiado.
- [ ] Transacciones modeladas.