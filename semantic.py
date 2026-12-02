class Semantic:

    def discover_mago_semantics(self, expressions: str) -> str:
        return {
            "matches": [
                {
                "expression": "telephone number",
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
                "expression": "person",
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

    def query_mago_data (self, source: any, fields: any, filters: any) -> str:
        return {
            "Name": "John",
            "LastName": "Smith",
            "Telephone1": "040 5657746",
            "Telephone2": "040 6657288"
        }

    
