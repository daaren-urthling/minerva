
## Prompt

> Qual è il numero di telefono di Mario Rossi?

## Semantic Extractor
Il modello LLM può svolgere implicitamente il ruolo di Semantic Extractor perché è già lui a leggere la domanda.

Sa che ha a disposizione il tool di grounding, che gli viene definito come segue:
```json
{
  "name": "discover_mago_semantics",
  "description": "Find Mago ontology elements and resources that represent the business concepts or information mentioned by the user in a natural-language expression. Use this tool when the user refers to business information, entities, properties or relationships and the corresponding Mago structures are not already known. Extract and submit concise semantic expressions separately when they represent different concepts.",
  "parameters": {
    "expressions": {
      "type": "array",
      "items": {
        "type": "string"
      },
      "description": "Concise business concepts or information needs extracted from the user's request. Submit distinct concepts separately, excluding specific entity names and literal values."
    }
  }
}
```
L'LLM quindi analizza il significato gestionale della frase e produce qualcosa di simile:
```json
{
  {
      "expressions": [
        "numero di telefono",
        "persona"
    ]
  }
}
``` 

## Grounding via Semantic Search
Ora si cercano: ``numero di telefono`` e ``persona`` nell'indice semantico costruito a partire dai Field dell'ontologia.

Il tool di grounding restituisce qualcosa del genere, con le probabilità di match delle singole espressioni:
```json
{
  "matches": [
    {
      "expression": "numero di telefono",
      "candidates": [
        {
          "uri": "customers:People_Telephone1",
          "score": 0.91,
          "columnName": "Telephone1",
          "description": "First Telephone Number",
          "owner": "customers:Customers_People"
        },
        {
          "uri": "customers:People_Telephone2",
          "score": 0.86,
          "columnName": "Telephone2",
          "description": "Second Telephone Number",
          "owner": "customers:Customers_People"
        }
      ]
    },
    {
      "expression": "persona",
      "candidates": [
        {
          "uri": "customers:People_Name",
          "score": 0.91,
          "description": "Name of the Person"
        },
        {
          "uri": "customers:People_LastName",
          "score": 0.91,
          "description": "Last Name of the Person"
        },
        {
          "uri": "customers:Customers_People",
          "score": 0.80,
        }
      ]
    }
  ]
}
```
Con una semplice query SPARQL si capisce a che DBT e quindi document appartengono
```sparql
SELECT ?field ?dbt
WHERE {
VALUES ?field {
        customers:People_Telephone1
        customers:People_Telephone2
        customers:People_Name
        customers:People_LastName
    }
    ?field mago:isFieldOf ?dbt .
}
```
che ritorna
```json
[
  {
    "field": "customers:People_Telephone1",
    "dbt": "customers:Customers_People"
  },
  {
    "field": "customers:People_Telephone2",
    "dbt": "customers:Customers_People"
  },
  {
    "field": "customers:People_Name",
    "dbt": "customers:Customers_People"
  },
  {
    "field": "customers:People_LastName",
    "dbt": "customers:Customers_People"
  }
]
```

L'analisi semantica ha quindi determinato qualcosa di simile:
```json
{
  "source": "customers:Customers_People",

  "filters": {
    "customers:People_Name": "Mario",
    "customers:People_LastName": "Rossi"
  },

  "select": [
    "customers:People_Telephone1",
    "customers:People_Telephone2"
  ]
}
```
## Tool di estrazione query_mago_data
L'LLM può essere istruito ad invocare un tool che fa le query, passandogli il json di cui sopra:
```json
{
  "name": "query_mago_data",
  "description": "Query actual business data from Mago ERP using ontology resources identified through semantic discovery.
Use this tool to retrieve business records and field values from Mago data sources.
Specify the data source, requested fields, and optional filters using ontology resource identifiers.
If the required resources are unknown, first use discover_mago_semantics.
Never invent resource identifiers, field names, or relationships.",
  "parameters": {
    "type": "object",
    "properties": {
      "source": {
        "type": "string",
        "description": "Ontology URI of the Mago DBT to query."
      },
      "fields": {
        "type": "array",
        "items": {
          "type": "string"
        },
        "description": "Ontology URIs of the fields to retrieve."
      },
      "filters": {
        "type": "array",
        "description": "Conditions used to select matching records.",
        "items": {
          "type": "object",
          "properties": {
            "field": {
              "type": "string"
            },
            "operator": {
              "type": "string",
              "enum": ["eq", "contains", "startsWith", "gt", "gte", "lt", "lte"]
            },
            "value": {
              "type": "string"
            }
          },
          "required": ["field", "operator", "value"]
        }
      }
    },
    "required": ["source", "fields"]
  }
}
```

Si estraggono sempre via SPARQL gli elementi da rintracciare nei metadati XML:
```sparql
SELECT ?dbtns ?filter1 ?filter2 ?column1 ?column2
WHERE {
    customers:Customers_People mago:namespace ?dbtns .
    customers:People_Name mago:columnName ?filter1 .
    customers:People_LastName mago:columnName ?filter2 .
    customers:People_Telephone1 mago:columnName ?column1 .
    customers:People_Telephone2 mago:columnName ?column2 .
}
```
risultato:
```json
[
  {
    "dbtns": "ERP.CustomersSuppliers.Documents.Customers.People",
    "filter1": "Name",
    "filter2": "LastName",
    "column1": "Telephone1",
    "column2": "Telephone2"
  }
]
```
(NOTA: se nelle ontologie oltre, o al posto, del namespace si mette già il nome fisico della tabella del DBT si evita di esaminare gli XML)

A livello di mapping fisico si può determinare quindi determinare:
```text
table -> MA_CustSuppPeople
filtri WHERE -> Name, LastName
colonne da tornare -> Telephone1, Telephone2
```
E la query, stile TableReader, è fatta.<br>
Valori di ritorno:
```json
[
    {
        "Name": "Mario",
        "LastName": "Rossi",
        "Telephone1": "0101234567",
        "Telephone2": ""
    }
]
```
