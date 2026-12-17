use reqwest::{blocking::Client, redirect::Policy};
use std::{env, error::Error, time::Duration};

fn main() -> Result<(), Box<dyn Error>> {
    let key = env::var("PETLIUM_API_KEY")?;
    if key.trim().is_empty() {
        return Err("Set PETLIUM_API_KEY".into());
    }
    let base = env::var("PETLIUM_API_URL").unwrap_or_else(|_| "https://api.petlium.dev".into());
    let query = env::args().nth(1).unwrap_or_else(|| "dog".into());
    let response = Client::builder()
        .timeout(Duration::from_secs(10))
        .redirect(Policy::none())
        .build()?
        .get(format!("{}/v1/species", base.trim_end_matches('/')))
        .bearer_auth(key)
        .query(&[("q", query.as_str()), ("lang", "pl"), ("limit", "5")])
        .send()?;
    if !response.status().is_success() {
        return Err(format!("Petlium HTTP {}", response.status()).into());
    }
    let page: serde_json::Value = response.json()?;
    println!("{page:#}");
    Ok(())
}
