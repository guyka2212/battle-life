using System.Net;
using System.Text;
using System.Text.Json.Nodes;
using BattleLife.CloudCode;
using Microsoft.Data.Sqlite;

namespace BattleLife.CloudCode.Tests;

/// <summary>A stand-in for a Turso database: speaks the same Hrana-over-HTTP v2 pipeline protocol
/// as Turso and runs each statement on an in-memory SQLite database (libSQL is SQLite underneath).
/// It loads the real backend/turso/schema.sql and seed.sql, so tests exercise the shipped SQL.</summary>
public sealed class FakeTurso : HttpMessageHandler, IDisposable
{
    public readonly SqliteConnection Db;
    readonly Dictionary<string, bool> _streams = new(); // baton -> transaction open
    int _nextBaton;
    public int Requests { get; private set; }
    public string? LastAuthHeader { get; private set; }

    public FakeTurso()
    {
        Db = new SqliteConnection("Data Source=:memory:");
        Db.Open();
        Exec(File.ReadAllText(RepoFile("backend/turso/schema.sql")));
        Exec(File.ReadAllText(RepoFile("backend/turso/seed.sql")));
        // Keep the seeded season live no matter when the tests run.
        Exec("UPDATE fightpass_seasons SET starts = '2000-01-01', ends = '2999-12-31' WHERE id = 1");
    }

    public TursoClient Client() => new("libsql://test-db.turso.io", "test-token", new HttpClient(this));

    public void Exec(string sql)
    {
        using var cmd = Db.CreateCommand();
        cmd.CommandText = sql;
        cmd.ExecuteNonQuery();
    }

    public List<string> Strings(string sql)
    {
        using var cmd = Db.CreateCommand();
        cmd.CommandText = sql;
        using var r = cmd.ExecuteReader();
        var list = new List<string>();
        while (r.Read()) list.Add(r.GetString(0));
        return list;
    }

    public long Scalar(string sql)
    {
        using var cmd = Db.CreateCommand();
        cmd.CommandText = sql;
        return Convert.ToInt64(cmd.ExecuteScalar());
    }

    public static string RepoFile(string rel)
    {
        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir != null && !File.Exists(Path.Combine(dir.FullName, rel))) dir = dir.Parent;
        return dir == null ? throw new FileNotFoundException(rel) : Path.Combine(dir.FullName, rel);
    }

    protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct)
    {
        Requests++;
        LastAuthHeader = request.Headers.Authorization?.ToString();
        if (request.RequestUri!.AbsoluteUri != "https://test-db.turso.io/v2/pipeline")
            return new HttpResponseMessage(HttpStatusCode.NotFound);

        var body = JsonNode.Parse(await request.Content!.ReadAsStringAsync(ct))!;
        var baton = body["baton"]?.GetValue<string>();
        if (baton != null && !_streams.ContainsKey(baton)) return new HttpResponseMessage(HttpStatusCode.BadRequest);
        baton ??= "b" + (++_nextBaton);
        _streams.TryAdd(baton, false);

        var results = new JsonArray();
        foreach (var req in body["requests"]!.AsArray())
        {
            var type = req!["type"]!.GetValue<string>();
            if (type == "close")
            {
                if (_streams[baton]) TryExec("ROLLBACK"); // a stream closed mid-transaction rolls back, as in libSQL
                _streams.Remove(baton);
                results.Add(new JsonObject { ["type"] = "ok", ["response"] = new JsonObject { ["type"] = "close" } });
                baton = null;
                continue;
            }
            results.Add(Execute(baton!, req["stmt"]!));
        }

        var resp = new JsonObject { ["baton"] = baton, ["base_url"] = null, ["results"] = results };
        return new HttpResponseMessage(HttpStatusCode.OK) { Content = new StringContent(resp.ToJsonString(), Encoding.UTF8, "application/json") };
    }

    void TryExec(string sql) { try { Exec(sql); } catch (SqliteException) { } }

    JsonObject Execute(string baton, JsonNode stmt)
    {
        var sql = stmt["sql"]!.GetValue<string>();
        try
        {
            using var cmd = Db.CreateCommand();
            cmd.CommandText = NumberPlaceholders(sql);
            var args = stmt["args"]?.AsArray() ?? new JsonArray();
            for (int i = 0; i < args.Count; i++) cmd.Parameters.AddWithValue("?" + (i + 1), FromArg(args[i]!));

            var cols = new JsonArray();
            var rows = new JsonArray();
            int affected;
            using (var r = cmd.ExecuteReader())
            {
                for (int c = 0; c < r.FieldCount; c++) cols.Add(new JsonObject { ["name"] = r.GetName(c), ["decltype"] = null });
                while (r.Read())
                {
                    var row = new JsonArray();
                    for (int c = 0; c < r.FieldCount; c++) row.Add(ToValue(r.IsDBNull(c) ? null : r.GetValue(c)));
                    rows.Add(row);
                }
                affected = Math.Max(0, r.RecordsAffected);
            }

            var head = sql.TrimStart().Split(' ', 2)[0].ToUpperInvariant();
            if (head == "BEGIN") _streams[baton] = true;
            if (head is "COMMIT" or "ROLLBACK" or "END") _streams[baton] = false;

            return new JsonObject
            {
                ["type"] = "ok",
                ["response"] = new JsonObject
                {
                    ["type"] = "execute",
                    ["result"] = new JsonObject { ["cols"] = cols, ["rows"] = rows, ["affected_row_count"] = affected, ["last_insert_rowid"] = null }
                }
            };
        }
        catch (SqliteException e)
        {
            return new JsonObject { ["type"] = "error", ["error"] = new JsonObject { ["message"] = e.Message, ["code"] = "SQLITE_ERROR" } };
        }
    }

    /// Turso takes plain '?' placeholders; Microsoft.Data.Sqlite binds by name, so number them.
    static string NumberPlaceholders(string sql)
    {
        var sb = new StringBuilder();
        int n = 0; bool inStr = false;
        foreach (var ch in sql)
        {
            if (ch == '\'') inStr = !inStr;
            if (ch == '?' && !inStr) { sb.Append('?').Append(++n); continue; }
            sb.Append(ch);
        }
        return sb.ToString();
    }

    static object FromArg(JsonNode a) => a["type"]!.GetValue<string>() switch
    {
        "null" => DBNull.Value,
        "integer" => long.Parse(a["value"]!.GetValue<string>()),
        "float" => a["value"]!.GetValue<double>(),
        "text" => a["value"]!.GetValue<string>(),
        var t => throw new NotSupportedException(t)
    };

    // Same value encoding Turso uses: integers as strings, floats as numbers.
    static JsonObject ToValue(object? v) => v switch
    {
        null => new JsonObject { ["type"] = "null" },
        long l => new JsonObject { ["type"] = "integer", ["value"] = l.ToString() },
        double d => new JsonObject { ["type"] = "float", ["value"] = d },
        _ => new JsonObject { ["type"] = "text", ["value"] = v.ToString() }
    };

    public new void Dispose() { Db.Dispose(); base.Dispose(); }
}
