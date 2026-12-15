# Components and implementation status

```mermaid
flowchart LR
  D[Developer platform.yaml] --> P[Implemented bounded core parser]
  P --> V[Implemented idp validate]
  P --> S[Implemented JSON Schema export]
  S --> G[Implemented native offline CI gates]
  G -. reviewed future path .-> C[Crossplane compositions: IDP-03]
  C -. approved reconciliation .-> E[Local emulator qualification: IDP-02]
  C -. future .-> R[Owned preview lifecycle: IDP-05]
  E -. future scoped telemetry .-> A[Separate AIOps control plane]
```

Solid arrows are current local validation. Dashed arrows are roadmap interfaces;
no running managed services or cross-repository integration is implied.
