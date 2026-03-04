# .NET 8 Web API - Clean Architecture (estructura inicial)

Solo estructura de carpetas (sin implementación), como primer paso.

```text
.
├── src/
│   ├── Api/
│   │   ├── Controllers/
│   │   ├── Endpoints/
│   │   ├── Middlewares/
│   │   ├── DependencyInjection/
│   │   ├── Program.cs
│   │   └── appsettings.json
│   ├── Application/
│   │   ├── Abstractions/
│   │   ├── Features/
│   │   │   └── Orders/
│   │   │       ├── Commands/
│   │   │       ├── Queries/
│   │   │       └── Dtos/
│   │   ├── Behaviors/
│   │   ├── DependencyInjection/
│   │   └── Common/
│   ├── Domain/
│   │   ├── Entities/
│   │   ├── ValueObjects/
│   │   ├── Events/
│   │   ├── Enums/
│   │   └── Exceptions/
│   └── Infrastructure/
│       ├── Persistence/
│       │   ├── Configurations/
│       │   ├── Migrations/
│       │   └── Repositories/
│       ├── ExternalServices/
│       ├── Identity/
│       ├── Logging/
│       └── DependencyInjection/
├── tests/
│   ├── UnitTests/
│   └── IntegrationTests/
├── Directory.Build.props
├── global.json
└── README.md
```

## Notas rápidas

- `Api` depende de `Application`.
- `Infrastructure` implementa contratos definidos en `Application`.
- `Domain` no depende de otras capas.
