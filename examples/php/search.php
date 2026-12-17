<?php
declare(strict_types=1);

$key = trim((string) getenv('PETLIUM_API_KEY'));
if ($key === '') {
    throw new RuntimeException('Set PETLIUM_API_KEY');
}
$base = getenv('PETLIUM_API_URL') ?: 'https://api.petlium.dev';
$params = http_build_query(['q' => $argv[1] ?? 'dog', 'lang' => 'pl', 'limit' => 5]);
$curl = curl_init(rtrim($base, '/') . '/v1/species?' . $params);
curl_setopt_array($curl, [
    CURLOPT_HTTPHEADER => ["Authorization: Bearer $key"],
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_FOLLOWLOCATION => false,
    CURLOPT_TIMEOUT => 10,
]);
$body = curl_exec($curl);
$status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);
if ($body === false || $status !== 200) {
    throw new RuntimeException("Petlium request failed (HTTP $status)");
}
$page = json_decode($body, false, 512, JSON_THROW_ON_ERROR);
echo json_encode($page, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR), PHP_EOL;
