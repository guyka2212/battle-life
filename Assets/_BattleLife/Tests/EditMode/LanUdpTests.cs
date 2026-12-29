using System.Threading;
using BattleLife.Network;
using NUnit.Framework;
using Unity.Collections;
using Unity.Networking.Transport;

namespace BattleLife.Tests
{
    /// qa #2: after a client process dies, a LAN host must still accept new players.
    public class LanUdpTests
    {
        static NetworkDriver Driver(bool lan) => lan
            ? NetworkDriver.Create(LanUdpInterface.Create().WrapToUnmanaged())
            : NetworkDriver.Create(new UDPNetworkInterface());

        static void Pump(params NetworkDriver[] drivers)
        {
            foreach (var d in drivers) if (d.IsCreated) d.ScheduleUpdate().Complete();
        }

        static bool Connects(ref NetworkDriver server, out NetworkConnection serverSide, ushort port, out NetworkDriver client, bool lan)
        {
            client = Driver(lan);
            var c = client.Connect(NetworkEndpoint.LoopbackIpv4.WithPort(port));
            serverSide = default;
            for (int i = 0; i < 300; i++)
            {
                Pump(server, client);
                var a = server.Accept();
                if (a.IsCreated) serverSide = a;
                while (client.PopEventForConnection(c, out _) != NetworkEvent.Type.Empty) { }
                if (serverSide.IsCreated && client.GetConnectionState(c) == NetworkConnection.State.Connected) return true;
                Thread.Sleep(5);
            }
            return false;
        }

        /// The client dies without a word; the host keeps sending to it (each send makes Windows answer
        /// "port unreachable"); then a new client must still get in.
        static bool JoinAfterCrash(bool lan)
        {
            ushort port = (ushort)UnityEngine.Random.Range(41000, 49000);
            var server = Driver(lan);
            try
            {
                Assert.AreEqual(0, server.Bind(NetworkEndpoint.LoopbackIpv4.WithPort(port)));
                Assert.AreEqual(0, server.Listen());
                Assert.IsTrue(Connects(ref server, out var dead, port, out var first, lan), "first client connects");
                first.Dispose();   // the crash: no disconnect message
                for (int i = 0; i < 1500; i++)
                {
                    if (server.BeginSend(dead, out var w) == 0) { w.WriteInt(i); server.EndSend(w); }
                    if (i % 4 == 0) { Pump(server); Thread.Sleep(8); }   // spread out: Windows rate-limits its ICMP answers
                }
                Pump(server);
                bool ok = Connects(ref server, out _, port, out var second, lan);
                second.Dispose();
                return ok;
            }
            finally { server.Dispose(); }
        }

        [Test]
        public void LanHost_AcceptsANewClient_AfterAClientCrash()
        {
            Assert.IsTrue(JoinAfterCrash(lan: true));
        }

        [Test]
        public void Endpoints_RoundTrip()
        {
            var ip = new System.Net.IPEndPoint(System.Net.IPAddress.Parse("192.168.1.23"), 7777);
            var e = LanUdpInterface.ToNetworkEndpoint(ip);
            Assert.AreEqual(7777, e.Port);
            Assert.AreEqual(ip, LanUdpInterface.ToIpEndPoint(e));
            Assert.AreEqual("192.168.1.23:7777", e.ToString());
        }

        /// The cause, shown on the stock interface (Windows only; kept explicit so it never fails a normal run).
        [Test, Explicit("diagnostic: shows the stock UDP interface going deaf after a client crash")]
        public void StockUdp_GoesDeafAfterAClientCrash()
        {
            Assert.IsFalse(JoinAfterCrash(lan: false));
        }
    }
}
