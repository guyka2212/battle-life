using System;
using System.Collections.Generic;
using System.Net;
using System.Net.Sockets;
using Unity.Collections;
using Unity.Jobs;
using Unity.Netcode.Transports.UTP;
using Unity.Networking.Transport;
using UnityEngine;

namespace BattleLife.Network
{
    /// <summary>
    /// Direct (LAN / IP) matches use this UDP socket instead of Unity Transport's own one (qa round 2, #2).
    ///
    /// Why: when a client process dies, the host keeps sending to it until it times out. Windows answers every
    /// packet with "port unreachable", and the next receive on the host's UDP socket then fails (WSAECONNRESET).
    /// Unity Transport's UDP interface counts such a receive as failed but never gives its packet buffer back,
    /// so after a few hundred of them every receive buffer is gone and the host hears nothing again: nobody can
    /// join, and players still in the match stop being heard as well. Measured: the host's received-packet count
    /// stopped for good after a client was killed.
    ///
    /// This interface turns that Windows behaviour off on the socket (SIO_UDP_CONNRESET), and ignores such an
    /// error if it still comes. It uses only Unity Transport's public custom-interface API and runs on the main
    /// thread (small packet counts). Relay parties are not affected (their socket only talks to the Relay server)
    /// and keep the stock driver.
    /// </summary>
    public struct LanUdpInterface : INetworkInterface
    {
        /// The managed state lives in a class: the struct is copied by the driver.
        sealed class State
        {
            public Socket Socket;
            public byte[] Buffer;
            public EndPoint From = new IPEndPoint(IPAddress.Any, 0);
            public readonly Dictionary<EndPoint, NetworkEndpoint> ToNetwork = new();
            public readonly Dictionary<NetworkEndpoint, IPEndPoint> ToIp = new();
            public int Resets;   // "port unreachable" errors seen (would have cost a buffer each before)
        }

        State _s;

        /// Always make it through here: the driver works on copies of the struct, so the state must exist
        /// (and be shared by every copy) before it is handed over.
        public static LanUdpInterface Create() => new LanUdpInterface { _s = new State() };

        /// Windows: stop reporting ICMP "port unreachable" as an error on later receives.
        const int SioUdpConnReset = -1744830452;   // _WSAIOW(IOC_VENDOR, 12)

        /// Total "port unreachable" errors this process ignored (diagnostics and tests).
        public static int ResetsIgnored;

        public NetworkEndpoint LocalEndpoint =>
            _s?.Socket?.LocalEndPoint is IPEndPoint ip ? ToNetworkEndpoint(ip) : NetworkEndpoint.AnyIpv4;

        public int Initialize(ref NetworkSettings settings, ref int packetPadding)
        {
            var cfg = settings.GetNetworkConfigParameters();
            _s ??= new State();
            _s.Buffer = new byte[Mathf.Max(cfg.maxMessageSize, 1500) + 1];
            return 0;
        }

        public void Dispose() => Close();

        void Close()
        {
            if (_s?.Socket != null) { _s.Socket.Close(); _s.Socket = null; }
        }

        public int Bind(NetworkEndpoint endpoint)
        {
            try
            {
                Close();
                var socket = new Socket(AddressFamily.InterNetwork, SocketType.Dgram, ProtocolType.Udp) { Blocking = false };
                if (Application.platform is RuntimePlatform.WindowsPlayer or RuntimePlatform.WindowsEditor or RuntimePlatform.WindowsServer)
                {
                    try { socket.IOControl(SioUdpConnReset, new byte[] { 0, 0, 0, 0 }, null); }
                    catch (Exception e) { Debug.LogWarning("[LanUdp] could not turn off UDP connection reset: " + e.Message); }
                }
                socket.ReceiveBufferSize = 1 << 20;
                socket.SendBufferSize = 1 << 20;
                socket.Bind(ToIpEndPoint(endpoint));
                _s.Socket = socket;
                return 0;
            }
            catch (SocketException e)
            {
                Debug.LogError($"[LanUdp] could not bind {endpoint}: {e.SocketErrorCode}");
                return (int)Unity.Networking.Transport.Error.StatusCode.NetworkSocketError;
            }
        }

        public int Listen() => 0;

        public unsafe JobHandle ScheduleReceive(ref ReceiveJobArguments arguments, JobHandle dep)
        {
            dep.Complete();
            var s = _s;
            if (s?.Socket == null) return default;
            var queue = arguments.ReceiveQueue;
            while (true)
            {
                int n;
                try
                {
                    if (s.Socket.Available <= 0) break;
                    n = s.Socket.ReceiveFrom(s.Buffer, ref s.From);
                }
                catch (SocketException e) when (e.SocketErrorCode == SocketError.ConnectionReset)
                {
                    s.Resets++; ResetsIgnored++;   // a dead peer's "port unreachable": nothing lost, go on
                    continue;
                }
                catch (SocketException e) when (e.SocketErrorCode == SocketError.WouldBlock)
                {
                    break;
                }
                catch (SocketException e) when (e.SocketErrorCode == SocketError.MessageSize)
                {
                    continue;   // larger than any packet of ours: drop it
                }
                if (n <= 0 || n >= s.Buffer.Length) continue;
                if (!queue.EnqueuePacket(out var packet))
                {
                    arguments.ReceiveResult.ErrorCode = (int)Unity.Networking.Transport.Error.StatusCode.NetworkReceiveQueueFull;
                    break;
                }
                fixed (byte* data = s.Buffer) packet.AppendToPayload(data, n);
                packet.EndpointRef = Network(s, s.From);
            }
            return default;
        }

        public unsafe JobHandle ScheduleSend(ref SendJobArguments arguments, JobHandle dep)
        {
            dep.Complete();
            var s = _s;
            if (s?.Socket == null) return default;
            var queue = arguments.SendQueue;
            for (int i = 0; i < queue.Count; i++)
            {
                var packet = queue[i];
                int n = packet.Length;
                if (n <= 0 || n > s.Buffer.Length) continue;
                fixed (byte* data = s.Buffer) packet.CopyPayload(data, n);
                try { s.Socket.SendTo(s.Buffer, 0, n, SocketFlags.None, Ip(s, packet.EndpointRef)); }
                catch (SocketException) { /* full buffer or unreachable peer: UDP may drop, the pipelines resend */ }
            }
            return default;
        }

        static NetworkEndpoint Network(State s, EndPoint from)
        {
            if (s.ToNetwork.TryGetValue(from, out var e)) return e;
            var ip = (IPEndPoint)from;
            e = ToNetworkEndpoint(ip);
            if (s.ToNetwork.Count > 4096) s.ToNetwork.Clear();
            s.ToNetwork[new IPEndPoint(ip.Address, ip.Port)] = e;   // From is reused: store a copy
            return e;
        }

        static IPEndPoint Ip(State s, NetworkEndpoint e)
        {
            if (s.ToIp.TryGetValue(e, out var ip)) return ip;
            ip = ToIpEndPoint(e);
            if (s.ToIp.Count > 4096) s.ToIp.Clear();
            s.ToIp[e] = ip;
            return ip;
        }

        public static NetworkEndpoint ToNetworkEndpoint(IPEndPoint ip)
        {
            var e = NetworkEndpoint.AnyIpv4.WithPort((ushort)ip.Port);
            using var raw = new NativeArray<byte>(ip.Address.MapToIPv4().GetAddressBytes(), Allocator.Temp);
            e.SetRawAddressBytes(raw, NetworkFamily.Ipv4);
            return e;
        }

        public static IPEndPoint ToIpEndPoint(NetworkEndpoint e)
        {
            using var raw = e.GetRawAddressBytes();
            var bytes = raw.Length >= 4 ? new[] { raw[0], raw[1], raw[2], raw[3] } : new byte[4];
            return new IPEndPoint(new IPAddress(bytes), e.Port);
        }
    }

    /// <summary>Builds the NGO transport's driver: <see cref="LanUdpInterface"/> for direct IP matches, the stock
    /// driver for everything else (Relay, WebSockets).</summary>
    public class LanDriverConstructor : INetworkStreamDriverConstructor
    {
        public void CreateDriver(UnityTransport transport, out NetworkDriver driver,
            out NetworkPipeline unreliableFragmentedPipeline,
            out NetworkPipeline unreliableSequencedFragmentedPipeline,
            out NetworkPipeline reliableSequencedPipeline)
        {
            if (transport.Protocol != UnityTransport.ProtocolType.UnityTransport || transport.UseWebSockets)
            {
                ((INetworkStreamDriverConstructor)transport).CreateDriver(transport, out driver,
                    out unreliableFragmentedPipeline, out unreliableSequencedFragmentedPipeline, out reliableSequencedPipeline);
                return;
            }
            driver = NetworkDriver.Create(LanUdpInterface.Create().WrapToUnmanaged(), transport.GetDefaultNetworkSettings());
            transport.GetDefaultPipelineConfigurations(ref driver,
                out var unreliableFragmented, out var unreliableSequencedFragmented, out var reliableSequenced);
            unreliableFragmentedPipeline = driver.CreatePipeline(unreliableFragmented);
            unreliableSequencedFragmentedPipeline = driver.CreatePipeline(unreliableSequencedFragmented);
            reliableSequencedPipeline = driver.CreatePipeline(reliableSequenced);
        }
    }
}
