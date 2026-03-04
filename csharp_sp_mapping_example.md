# Ejemplo: mapear un Stored Procedure a `IEnumerable<T>` en C#

Este ejemplo reemplaza un `DataTable` por una lista fuertemente tipada para el SP `dbo.Contrat_Achat_ResumeExcel_Select`.

## DTO (modelo tipado)

```csharp
public sealed class AchatResumeDto
{
    public string Produit { get; init; } = string.Empty;
    public string Fournisseur { get; init; } = string.Empty;
    public int NumeroCommande { get; init; }
    public int NumeroContrat { get; init; }
    public int QteEnCommande { get; init; }
    public int QteRecu { get; init; }
    public int BackOrder { get; init; }
    public string Commentaire { get; init; } = string.Empty;
    public string Etat { get; init; } = string.Empty;
    public string FactureNumero { get; init; } = string.Empty;
    public decimal PrixAchat { get; init; }
}
```

## Repositorio / método ADO.NET

```csharp
using System;
using System.Collections.Generic;
using System.Configuration;
using System.Data;
using System.Data.SqlClient;

private IEnumerable<AchatResumeDto> GetAchatExcelByDistributeur(int? idDistributeur)
{
    var results = new List<AchatResumeDto>();
    string? connection = ConfigurationManager.ConnectionStrings["PlanificationConnectionString"]?.ConnectionString;

    if (string.IsNullOrWhiteSpace(connection))
        throw new InvalidOperationException("Missing connection string: PlanificationConnectionString");

    using var con = new SqlConnection(connection);
    using var cmd = new SqlCommand("dbo.Contrat_Achat_ResumeExcel_Select", con)
    {
        CommandType = CommandType.StoredProcedure,
        CommandTimeout = 30
    };

    cmd.Parameters.Add("@idDistributeur", SqlDbType.Int).Value =
        (object?)idDistributeur ?? DBNull.Value;

    con.Open();
    using var reader = cmd.ExecuteReader();

    // Nota: usamos aliases ASCII desde SQL para evitar acentos y espacios en nombres de columna.
    int ordProduit = reader.GetOrdinal("Produit");
    int ordFournisseur = reader.GetOrdinal("Fournisseur");
    int ordNumeroCommande = reader.GetOrdinal("NumeroCommande");
    int ordNumeroContrat = reader.GetOrdinal("NumeroContrat");
    int ordQteEnCommande = reader.GetOrdinal("QteEnCommande");
    int ordQteRecu = reader.GetOrdinal("QteRecu");
    int ordBackOrder = reader.GetOrdinal("BackOrder");
    int ordCommentaire = reader.GetOrdinal("Commentaire");
    int ordEtat = reader.GetOrdinal("Etat");
    int ordFactureNumero = reader.GetOrdinal("FactureNumero");
    int ordPrixAchat = reader.GetOrdinal("PrixAchat");

    while (reader.Read())
    {
        results.Add(new AchatResumeDto
        {
            Produit = reader.IsDBNull(ordProduit) ? string.Empty : reader.GetString(ordProduit),
            Fournisseur = reader.IsDBNull(ordFournisseur) ? string.Empty : reader.GetString(ordFournisseur),
            NumeroCommande = reader.IsDBNull(ordNumeroCommande) ? 0 : reader.GetInt32(ordNumeroCommande),
            NumeroContrat = reader.IsDBNull(ordNumeroContrat) ? 0 : reader.GetInt32(ordNumeroContrat),
            QteEnCommande = reader.IsDBNull(ordQteEnCommande) ? 0 : reader.GetInt32(ordQteEnCommande),
            QteRecu = reader.IsDBNull(ordQteRecu) ? 0 : reader.GetInt32(ordQteRecu),
            BackOrder = reader.IsDBNull(ordBackOrder) ? 0 : reader.GetInt32(ordBackOrder),
            Commentaire = reader.IsDBNull(ordCommentaire) ? string.Empty : reader.GetString(ordCommentaire),
            Etat = reader.IsDBNull(ordEtat) ? string.Empty : reader.GetString(ordEtat),
            FactureNumero = reader.IsDBNull(ordFactureNumero) ? string.Empty : reader.GetString(ordFactureNumero),
            PrixAchat = reader.IsDBNull(ordPrixAchat) ? 0m : reader.GetDecimal(ordPrixAchat)
        });
    }

    return results;
}
```

## SQL recomendado (aliases sin acentos/espacios)

Si hoy el SP retorna columnas como:

- `NUMÉRO DE COMMANDE`
- `QTÉ REÇU`
- `PRIX D'ACHAT`

es mejor exponer aliases estables, por ejemplo:

```sql
SELECT
    [PRODUIT] AS Produit,
    [FOURNISSEUR] AS Fournisseur,
    [NUMÉRO DE COMMANDE] AS NumeroCommande,
    [NUMÉRO DE CONTRAT] AS NumeroContrat,
    [QTÉ EN COMMANDE] AS QteEnCommande,
    [QTÉ REÇU] AS QteRecu,
    [B/O] AS BackOrder,
    [COMMENTAIRE] AS Commentaire,
    [ÉTAT] AS Etat,
    [# FACTURE] AS FactureNumero,
    [PRIX D'ACHAT] AS PrixAchat
FROM ...;
```

## ¿Es mejor no tener acentos en nombres de columna?

Sí, para integraciones de código es recomendable evitar acentos, espacios y símbolos.

Regla práctica:

- **Base física**: puedes mantener nombres legacy si ya existen.
- **Salida de SP/API**: usar aliases ASCII (`NumeroCommande`, `QteRecu`, `PrixAchat`) para simplificar mapeo, refactors y soporte multi-idioma.

## Convención recomendada de carpetas para entidades mapeadas desde SP

Si quieres mantener un estándar claro en C#, evita mezclar estas clases con entidades de dominio (`Entity`) o con modelos de API.

Recomendación práctica:

- Carpeta para resultados de SP: `StoredProcedureResults` (o `SpResults` si prefieres corto).
- Namespace alineado: `TuProyecto.Data.StoredProcedureResults`.
- Nombre de clase: `<NombreCasoUso>SpResult` o `<NombreCasoUso>Dto`.

Ejemplo de estructura:

```text
src/
  TuProyecto.Data/
    StoredProcedureResults/
      AchatResumeSpResult.cs
    Repositories/
      AchatRepository.cs
```

Regla de oro:

- Usa `Entity` para tablas de dominio (persistencia principal).
- Usa `SpResult`/`Dto` para proyecciones de SP (lectura/reportes).
- No reutilices `SpResult` como entidad de escritura.


## ¿Puede llamarse `Modeles` o usar singular?

Recomendación:

- Evita `Modeles` (mezcla inglés/francés y además es poco estándar en C#).
- Si usas inglés, usa **`Models`** (plural) para una carpeta genérica.
- Si quieres máxima claridad para este caso, mejor **`StoredProcedureResults`** (plural y específico).
- En singular para carpeta (`Model`, `StoredProcedureResult`) no es lo habitual; en .NET se prefiere plural para colecciones de tipos.

Ejemplo sugerido:

```text
TuProyecto.Data/
  StoredProcedureResults/
    AchatResumeSpResult.cs
```

Si tu arquitectura ya usa `Models`, puedes mantenerlo, pero considera subcarpeta para evitar mezcla:

```text
TuProyecto.Data/
  Models/
    StoredProcedureResults/
      AchatResumeSpResult.cs
```
