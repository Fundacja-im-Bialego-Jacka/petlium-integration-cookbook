# Search for a species with the official SDKs

All seven server clients make the same request as the [REST quickstart](../docs/authentication.md). Search for `dog`, request Polish names with `lang=pl` and return up to five matches. Compare the stable IDs across languages.

## Before you start

Clone the [SDK repository](https://github.com/Fundacja-im-Bialego-Jacka/petlium-sdk), then follow the installation link for your language. Replace `/path/to/petlium-sdk` with the absolute path to the checkout.

```sh
git clone https://github.com/Fundacja-im-Bialego-Jacka/petlium-sdk.git
export PETLIUM_API_URL=https://api.petlium.dev
```

The SDKs default to `https://api.petlium.dev` and work without a key. Optionally set `PETLIUM_API_KEY` on your server for partner limits and usage tracking. To call the API without an SDK, see the [direct HTTP examples](../README.md#search-for-a-species-in-your-language).

## TypeScript

[Install the TypeScript SDK](https://github.com/Fundacja-im-Bialego-Jacka/petlium-sdk/tree/main/typescript) · Node.js 20+ (ESM)

```ts
import { Petlium } from "petlium";

const client = new Petlium();
const page = await client.listSpecies({
  q: "dog",
  lang: "pl",
  limit: 5,
});

for (const { id, name } of page.data) {
  console.log(id, name);
}
```

## Go

[Install the Go SDK](https://github.com/Fundacja-im-Bialego-Jacka/petlium-sdk/tree/main/go) · Go 1.17+

```go
package main

import (
    "context"
    "fmt"
    "log"

    "github.com/Fundacja-im-Bialego-Jacka/petlium-sdk/go"
)

func main() {
    client, err := petlium.FromEnv()
    if err != nil { log.Fatal(err) }
    page, err := client.ListSpecies(context.Background(), petlium.Filters{
        "q": "dog", "lang": "pl", "limit": "5",
    })
    if err != nil { log.Fatal(err) }
    for _, species := range page.Data {
        if species.Name != nil { fmt.Println(species.ID, *species.Name) }
    }
}
```

## Rust

[Install the Rust SDK](https://github.com/Fundacja-im-Bialego-Jacka/petlium-sdk/tree/main/rust) · Stable Rust (2024 edition)

```rust
fn main() -> Result<(), petlium::Error> {
    let client = petlium::Client::from_env()?;
    let page = client.list_species(&[("q", "dog"), ("lang", "pl"), ("limit", "5")])?;
    for species in page.data {
        println!("{} {:?}", species.id, species.name);
    }
    Ok(())
}
```

## Python

[Install the Python SDK](https://github.com/Fundacja-im-Bialego-Jacka/petlium-sdk/tree/main/python) · Python 3.11+

Run this example in your application directory with a separate virtual environment. From the cookbook root, the local `petlium.py` helper can shadow the installed SDK.

```python
from petlium import Client

client = Client()
page = client.list_species(q="dog", lang="pl", limit=5)
for species in page["data"]:
    print(species["id"], species["name"])
```

## PHP

[Install the PHP SDK](https://github.com/Fundacja-im-Bialego-Jacka/petlium-sdk/tree/main/php) · PHP 8.1+ with cURL

```php
<?php
require 'vendor/autoload.php';

$client = new Petlium\Client();
$page = $client->listSpecies(['q' => 'dog', 'lang' => 'pl', 'limit' => 5]);
foreach ($page['data'] as $species) {
    echo $species['id'], ' ', $species['name'], PHP_EOL;
}
```

## Ruby

[Install the Ruby SDK](https://github.com/Fundacja-im-Bialego-Jacka/petlium-sdk/tree/main/ruby) · Ruby 3.1+

```ruby
require "petlium"

client = Petlium::Client.new
page = client.list_species(q: "dog", lang: "pl", limit: 5)
page["data"].each { |species| p species.values_at("id", "name") }
```

## Java

[Install the Java SDK](https://github.com/Fundacja-im-Bialego-Jacka/petlium-sdk/tree/main/java) · JDK 17+ with Maven

```java
import dev.petlium.Client;
import java.util.Map;

class Search {
    public static void main(String[] args) throws Exception {
        var client = new Client();
        var page = client.listSpecies(Map.of("q", "dog", "lang", "pl", "limit", "5"));
        for (var species : page.data()) {
            System.out.println(species.id() + " " + species.name());
        }
    }
}
```

## Continue with a selected species

Store the selected ID. Display the translated name when present. A species without a name can still have a valid ID. Check `has_breeds` before showing a breed selector.

In TypeScript, pass the ID selected in the form to this server-side function. It fetches one page at a time. Pass the returned `next_cursor` on the next call with the same species and filters. Stop when it is null.

```ts
import { Petlium } from "petlium";

const client = new Petlium();

export function loadBreeds(speciesId: string, cursor?: string) {
  return client.listBreeds(speciesId, { lang: "pl", limit: 20, cursor });
}
```

For [animal profiles](animal-profiles.md), use a checkout with the seven profile methods. In TypeScript, call `client.listEyeColors({ breed_id: breedId, lang: "pl" })`. In Python, Ruby and Rust use `list_eye_colors`, in Go use `ListEyeColors`, and in PHP and Java use `listEyeColors`. The recipe lists the method names and return fields.

For [animal colors](animal-colors.md), use `client.listAnimalColors({ breed_id: breedId, category: "coat", strict: true })` in TypeScript. The Python, Ruby and Rust method is `list_animal_colors`, Go uses `ListAnimalColors`, and PHP and Java use `listAnimalColors`. Use the SDK checkout containing this method.

For [blood groups](blood-groups.md), call `client.listBloodGroups(speciesId, { classification: "clinical" })`. Keep the catalog metadata even when the data array is empty. For [taxonomy](taxonomy.md), pass a linked taxon ID from `species.taxa` to `client.getTaxon`.

See [pagination and identity](pagination.md) for merged IDs and [authentication](../docs/authentication.md) for HTTP errors. On a 429, wait for the number of seconds in `Retry-After` before sending another request.
