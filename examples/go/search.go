package main

import (
	"encoding/json"
	"fmt"
	"log"
	"net/http"
	"net/url"
	"os"
	"strings"
	"time"
)

func main() {
	key := strings.TrimSpace(os.Getenv("PETLIUM_API_KEY"))
	if key == "" {
		log.Fatal("Set PETLIUM_API_KEY")
	}
	base := strings.TrimRight(os.Getenv("PETLIUM_API_URL"), "/")
	if base == "" {
		base = "https://api.petlium.dev"
	}
	q := "dog"
	if len(os.Args) > 1 {
		q = os.Args[1]
	}
	params := url.Values{"q": {q}, "lang": {"pl"}, "limit": {"5"}}
	req, err := http.NewRequest(http.MethodGet, base+"/v1/species?"+params.Encode(), nil)
	if err != nil {
		log.Fatal(err)
	}
	req.Header.Set("Authorization", "Bearer "+key)
	client := http.Client{Timeout: 10 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	res, err := client.Do(req)
	if err != nil {
		log.Fatal(err)
	}
	defer res.Body.Close()
	if res.StatusCode != http.StatusOK {
		log.Fatal("Petlium HTTP ", res.Status)
	}
	var page json.RawMessage
	if err := json.NewDecoder(res.Body).Decode(&page); err != nil {
		log.Fatal(err)
	}
	fmt.Println(string(page))
}
