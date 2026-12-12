using System;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Windows.Forms;

namespace ControlESP32
{
    public partial class Form1 : Form
    {
        // Variable global para mantener abierta la conexión en todo el formulario
        Socket x;

        public Form1()
        {
            InitializeComponent();
        }

        // 1. BOTÓN CONECTAR
        private void btnConectar_Click(object sender, EventArgs e)
        {
            try
            {
                x = new Socket(AddressFamily.InterNetwork, SocketType.Stream, ProtocolType.Tcp);
                // Cambia esta IP por la que muestra Thonny en consola
                IPEndPoint miConexion = new IPEndPoint(IPAddress.Parse("192.168.30.33"), 2026);
                x.Connect(miConexion);
                MessageBox.Show("Conexión Satisfactoria");
            }
            catch (Exception ex)
            {
                MessageBox.Show("Error al conectar: " + ex.Message);
            }
        }

        // 2. BOTÓN ENCENDER LED
        private void btnEncender_Click(object sender, EventArgs e)
        {
            EnviarComando("RojoOn");
        }

        // 3. BOTÓN APAGAR LED
        private void btnApagar_Click(object sender, EventArgs e)
        {
            EnviarComando("RojoOff");
        }

        // 4. BOTÓN DESCONECTAR / CERRAR
        private void btnDesconectar_Click(object sender, EventArgs e)
        {
            if (x != null && x.Connected)
            {
                EnviarComando("bye");
                x.Close();
                MessageBox.Show("Chau chau");
            }
        }

        // Método auxiliar para enviar texto al ESP32
        private void EnviarComando(string texto)
        {
            if (x != null && x.Connected)
            {
                byte[] mensaje = Encoding.UTF8.GetBytes(texto);
                x.Send(mensaje);
            }
            else
            {
                MessageBox.Show("Primero debes conectarte al ESP32.");
            }
        }
    }
}