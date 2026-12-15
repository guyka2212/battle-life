using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace BattleLife.CloudCode;

/// <summary>Minimal Turso / libSQL HTTP (Hrana over HTTP v2 pipeline) client.
/// Supports a stream (baton) so several statements can share one transaction.</summary>
public sealed class TursoClient
{
    static readonly HttpClient SharedHttp = new() { Timeout = TimeSpan.FromSeconds(10) };
    readonly HttpClient _http;
    readonly string _pipelineUrl;
    readonly string _token;

    /// <param name="http">Optional, for tests; production uses one shared client.</param>
    public TursoClient(string dbUrl, string token, HttpClient? http = null)
    {
        _http = http ?? SharedHttp;
        // Accept libsql://name.turso.io or https://name.turso.io
        var baseUrl = dbUrl.Replace("libsql://", "https://").TrimEnd('/');
        _pipelineUrl = baseUrl + "/v2/pipeline";
        _token = token;
    }

    public Session OpenSession() => new(this);

    public async Task<List<Dictionary<string, JsonNode?>>> QueryAsync(string sql, params object?[] args)
    {
        var s = OpenSession();
        var r = await s.ExecuteAsync(sql, args);
        await s.CloseAsync();
        return r.Rows;
    }

    public sealed class Result
    {
        public List<Dictionary<string, JsonNode?>> Rows { get; } = new();
        public long AffectedRows { get; set; }
    }

    public sealed class Session
    {
        readonly TursoClient _c;
        string? _baton;
        bool _closed;
        internal Session(TursoClient c) => _c = c;

        public async Task<Result> ExecuteAsync(string sql, params object?[] args)
        {
            var stmt = new JsonObject { ["sql"] = sql, ["args"] = new JsonArray(args.Select(ToArg).ToArray()) };
            var req = new JsonObject { ["type"] = "execute", ["stmt"] = stmt };
            var resp = await SendAsync(req, close: false);
            return Parse(resp);
        }

        public async Task CloseAsync()
        {
            if (_closed || _baton == null) { _closed = true; return; }
            await SendAsync(null, close: true);
            _closed = true;
        }

        async Task<JsonNode> SendAsync(JsonObject? request, bool close)
        {
            var requests = new JsonArray();
            if (request != null) requests.Add(request);
            if (close) requests.Add(new JsonObject { ["type"] = "close" });
            var body = new JsonObject { ["baton"] = _baton, ["requests"] = requests };

            using var msg = new HttpRequestMessage(HttpMethod.Post, _c._pipelineUrl)
            {
                Content = new StringContent(body.ToJsonString(), Encoding.UTF8, "application/json")
            };
            msg.Headers.Authorization = new AuthenticationHeaderValue("Bearer", _c._token);
            using var res = await _c._http.SendAsync(msg);
            var text = await res.Content.ReadAsStringAsync();
            if (!res.IsSuccessStatusCode) throw new Exception($"Turso HTTP {(int)res.StatusCode}");

            var root = JsonNode.Parse(text)!;
            _baton = root["baton"]?.GetValue<string>();
            var first = root["results"]![0]!;
            if (first["type"]!.GetValue<string>() == "error")
                throw new Exception("Turso error: " + first["error"]?["message"]);
            return first;
        }

        static Result Parse(JsonNode first)
        {
            var result = new Result();
            var r = first["response"]?["result"];
            if (r == null) return result;
            result.AffectedRows = r["affected_row_count"]?.GetValue<long>() ?? 0;
            var cols = r["cols"]!.AsArray().Select(c => c!["name"]!.GetValue<string>()).ToList();
            foreach (var row in r["rows"]!.AsArray())
            {
                var dict = new Dictionary<string, JsonNode?>();
                var cells = row!.AsArray();
                for (int i = 0; i < cols.Count; i++) dict[cols[i]] = cells[i]?["value"] is { } v ? JsonNode.Parse(v.ToJsonString()) : null;
                result.Rows.Add(dict);
            }
            return result;
        }

        static JsonNode ToArg(object? v) => v switch
        {
            null => new JsonObject { ["type"] = "null" },
            int or long => new JsonObject { ["type"] = "integer", ["value"] = Convert.ToInt64(v).ToString() },
            float or double => new JsonObject { ["type"] = "float", ["value"] = Convert.ToDouble(v) },
            bool b => new JsonObject { ["type"] = "integer", ["value"] = b ? "1" : "0" },
            _ => new JsonObject { ["type"] = "text", ["value"] = v.ToString() }
        };
    }
}

static class JsonNodeExt
{
    public static long AsLong(this JsonNode? n) => n == null ? 0 : long.Parse(n.ToString());
    public static string AsStr(this JsonNode? n) => n?.ToString() ?? "";
}
