import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

public class Search {
    public static void main(String[] args) throws Exception {
        String key = System.getenv("PETLIUM_API_KEY");
        if (key == null || key.isBlank()) throw new IllegalStateException("Set PETLIUM_API_KEY");
        String base = System.getenv().getOrDefault("PETLIUM_API_URL", "https://api.petlium.dev");
        String query = URLEncoder.encode(args.length == 0 ? "dog" : args[0], StandardCharsets.UTF_8);
        URI url = URI.create(base).resolve("/v1/species?lang=pl&limit=5&q=" + query);
        HttpRequest request = HttpRequest.newBuilder(url)
            .timeout(Duration.ofSeconds(10))
            .header("Authorization", "Bearer " + key.trim())
            .GET().build();
        var response = HttpClient.newHttpClient().send(request, HttpResponse.BodyHandlers.ofString());
        if (response.statusCode() != 200) {
            throw new IllegalStateException("Petlium HTTP " + response.statusCode());
        }
        System.out.println(response.body());
    }
}
