require 'json'
require 'net/http'
require 'uri'

key = ENV.fetch('PETLIUM_API_KEY', '').strip
abort 'Set PETLIUM_API_KEY' if key.empty?
url = URI.join(ENV.fetch('PETLIUM_API_URL', 'https://api.petlium.dev'), '/v1/species')
url.query = URI.encode_www_form(q: ARGV.first || 'dog', lang: 'pl', limit: 5)
request = Net::HTTP::Get.new(url)
request['Authorization'] = "Bearer #{key}"
response = Net::HTTP.start(url.host, url.port, use_ssl: url.scheme == 'https',
                           open_timeout: 5, read_timeout: 10) { |http| http.request(request) }
abort "Petlium HTTP #{response.code}" unless response.is_a?(Net::HTTPSuccess)
puts JSON.pretty_generate(JSON.parse(response.body))
