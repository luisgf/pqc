# Migración postcuántica: estado real del soporte y lo que cuesta

6 de diciembre de 2026 · [luisgf](https://github.com/luisgf)

Detrás de la frase "ya soportamos criptografía postcuántica" caben cosas muy distintas. La versión corta: el cifrado del canal está razonablemente resuelto en casi todas las plataformas actuales, y la autenticación (certificados, tokens, Kerberos, Wi-Fi) va varios años por detrás. Este artículo recoge el estado a diciembre de 2026, con cifras de tamaños y de rendimiento para poder estimar qué supone la migración en una infraestructura real.

## Por qué 2026 ha cambiado la conversación

Durante años el argumento para migrar fue uno solo: quien capture hoy tráfico protegido con Diffie-Hellman de curva elíptica podrá descifrarlo el día que disponga de un ordenador cuántico suficientemente grande. Es el "recolectar ahora, descifrar después", y por eso el establecimiento de claves fue siempre lo primero de la lista. La autenticación podía esperar, porque una firma falsificada en el futuro no compromete una sesión del pasado.

Ese reparto de urgencias ya no resulta tan cómodo. En primavera, Google comunicó una mejora sustancial del algoritmo cuántico contra curvas elípticas y adelantó a 2029 su propio objetivo de migración. Casi a la vez, Oratomic publicó una estimación de unos 10.000 cúbits de átomos neutros para romper P-256 ([resumen de Cloudflare, abril de 2026](https://blog.cloudflare.com/post-quantum-roadmap/)). Ninguno de los dos resultados equivale a una máquina funcionando, pero ambos recortan el margen que se daba por supuesto.

Los reguladores han ido en la misma dirección:

- **NIST** publicó el 27 de octubre de 2026 la versión final del [IR 8547](https://csrc.nist.gov/pubs/ir/8547/final). RSA, ECDSA, EdDSA, DH y ECDH quedan desaconsejados después de 2030 y prohibidos después de 2035. Los sistemas federales de alto impacto deben tener establecimiento de claves postcuántico el 31 de diciembre de 2030 y firmas el 31 de diciembre de 2031. El documento recomienda ML-KEM-768 como parámetro por defecto y admite esquemas híbridos.
- **La Unión Europea** aprobó en junio de 2025 su [hoja de ruta coordinada](https://digital-strategy.ec.europa.eu/en/library/coordinated-implementation-roadmap-transition-post-quantum-cryptography): planes nacionales y primeros pasos antes de que acabe 2026, sistemas de alto riesgo migrados antes de que acabe 2030 y el resto, en lo posible, antes de que acabe 2035.
- **En España**, el CCN publicó en julio la guía CCN-TEC 009 y en noviembre la [hoja de ruta nacional](https://www.ccn.cni.es/index.php/es/docman/documentos-publicos/boletines-pytec/531-hoja-de-ruta-de-la-transicion-a-criptografia-postcuantica-en-espana/file). Pide inventario criptográfico, clasificación de casos de uso y pilotos planificados antes del 31 de mayo de 2027, los sistemas de riesgo alto migrados antes del 31 de diciembre de 2030 y los de riesgo medio antes del 31 de diciembre de 2035. Por sí sola no crea obligaciones jurídicas; se hará exigible a través del ENS y de la normativa sectorial.

La última semana ha añadido tensión. El 30 de noviembre Anthropic publicó cuatro trabajos teóricos sobre retículas, entre ellos un algoritmo cuántico contra Module-LWE, el problema matemático en el que se apoyan ML-KEM y ML-DSA. El [NCSC británico](https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research), el grupo de revisión CIRG y [Cloudflare](https://blog.cloudflare.com/pq-is-still-safe/) coinciden en que el resultado es asintótico y no amenaza los parámetros estandarizados. Aun así, el 2 de diciembre la [NSA pidió acelerar](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) la migración en los sistemas de seguridad nacional, y al día siguiente [Cloudflare adelantó de 2029 a 2027](https://blog.cloudflare.com/project-quantum-leap/) su objetivo de ser postcuántica por completo.

Mi lectura es doble. Los algoritmos nuevos siguen siendo la mejor opción disponible. Y conviene c desplegarlos en modo híbrido y con capacidad real de cambiar de algoritmo, porque el criptoanálisis no se ha detenido, ni el cuántico ni el asistido por IA.

## Qué se ha estandarizado y cuánto ocupa

NIST publicó en agosto de 2024 tres estándares: FIPS 203 (ML-KEM, antes Kyber) para establecer claves, FIPS 204 (ML-DSA, antes Dilithium) para firmar y FIPS 205 (SLH-DSA, antes SPHINCS+) como firma de respaldo basada solo en funciones hash. Quedan dos en camino: FN-DSA (Falcon), con firmas más compactas, y HQC, un segundo KEM basado en códigos pensado como alternativa por si las retículas dieran un disgusto.

La aritmética de estos algoritmos es rápida. Lo que cambia de orden de magnitud es el tamaño de lo que viaja por la red y de lo que se guarda en un certificado o en un chip.

**Establecimiento de clave (bytes)**

| Algoritmo | Clave pública | Clave privada | Lo que envía el otro extremo | Categoría NIST |
| --- | --- | --- | --- | --- |
| X25519 | 32 | 32 | 32 | clásico |
| ECDH P-256 | 65 | 32 | 65 | clásico |
| RSA-2048 (transporte de clave) | 256 | unos 1.200 | 256 | clásico |
| ML-KEM-512 | 800 | 1.632 | 768 | 1 |
| ML-KEM-768 | 1.184 | 2.400 | 1.088 | 3 |
| ML-KEM-1024 | 1.568 | 3.168 | 1.568 | 5 |
| X25519MLKEM768 (híbrido TLS) | 1.216 | 2.432 | 1.120 | 3 |

**Firma (bytes)**

| Algoritmo | Clave pública | Clave privada | Firma | Categoría NIST |
| --- | --- | --- | --- | --- |
| Ed25519 | 32 | 32 | 64 | clásico |
| ECDSA P-256 | 65 | 32 | 64 | clásico |
| RSA-2048 | 256 | unos 1.200 | 256 | clásico |
| ML-DSA-44 | 1.312 | 2.560 | 2.420 | 2 |
| ML-DSA-65 | 1.952 | 4.032 | 3.309 | 3 |
| ML-DSA-87 | 2.592 | 4.896 | 4.627 | 5 |
| SLH-DSA-SHA2-128s | 32 | 64 | 7.856 | 1 |
| SLH-DSA-SHA2-128f | 32 | 64 | 17.088 | 1 |
| SLH-DSA-SHA2-256s | 64 | 128 | 29.792 | 5 |
| FN-DSA-512 (pendiente de FIPS) | 897 | 1.281 | unos 666 | 1 |

Dos lecturas rápidas. Un intercambio híbrido X25519MLKEM768 añade algo más de 1,1 KB en cada sentido respecto a X25519 solo. Y una firma ML-DSA-65 ocupa unas 50 veces lo que una ECDSA P-256, con una clave pública 30 veces mayor. La primera cifra es asumible casi en cualquier sitio. La segunda es la que condiciona certificados, tokens y dispositivos con poca memoria.

Un detalle práctico que suele pasarse por alto: las claves privadas de ML-KEM y ML-DSA pueden guardarse como semilla (64 y 32 bytes) y expandirse al cargarlas. Los perfiles X.509 del IETF (RFC 9935 y RFC 9881) admiten ese formato, lo que alivia bastante el almacenamiento en HSM y tarjetas.

## Coste de cómputo: generar claves, encapsular y firmar

En CPU, ML-KEM cuesta lo mismo que una curva elíptica y ML-DSA firma con un coste del orden del de RSA. Generar claves deja de ser una operación cara.

Las cifras siguientes están tomadas en una misma máquina para que sean comparables entre sí: VM x86-64 con dos vCPU Intel Xeon a 2,1 GHz (AVX-512), OpenSSL 4.0.2 a través de pyca/cryptography 50.0.1, un solo hilo. Son microsegundos por operación, mediana de varias series. Al ser una VM compartida, la variación entre series ronda el 20 %, así que importan los órdenes de magnitud y no el último dígito.

**Establecimiento de clave (µs por operación)**

| Algoritmo | Generar par | Servidor: derivar o encapsular | Cliente: derivar o desencapsular |
| --- | --- | --- | --- |
| X25519 | 33 | 30 | 30 |
| ECDH P-256 | 15 | 61 | 61 |
| ML-KEM-768 | 87 | 21 | 36 |
| ML-KEM-1024 | 127 | 29 | 50 |

En un handshake con X25519 cada extremo genera un par y deriva el secreto: unos 63 µs por lado. Al pasar al híbrido X25519MLKEM768, el cliente suma la generación del par ML-KEM y el desencapsulado (unos 123 µs más) y el servidor solo un encapsulado (unos 21 µs más). Cuadra con lo que publicó AWS al activarlo en KMS: entre 80 y 150 µs adicionales de cómputo por handshake ([AWS Security Blog](https://aws.amazon.com/blogs/security/ml-kem-post-quantum-tls-now-supported-in-aws-kms-acm-and-secrets-manager)).

**Firma (µs por operación)**

| Algoritmo | Generar par | Firmar | Verificar |
| --- | --- | --- | --- |
| RSA-2048 | 45.000 | 300 | 24 |
| RSA-3072 | 130.000 | 1.040 | 49 |
| ECDSA P-256 | 15 | 25 | 72 |
| Ed25519 | 32 | 31 | 91 |
| ML-DSA-44 | 109 | 620 | 119 |
| ML-DSA-65 | 167 | 920 | 179 |
| ML-DSA-87 | 258 | 1.200 | 258 |

Lo que se desprende de la tabla:

- **Generación de claves.** Un par ML-DSA-65 sale en menos de 0,2 ms. Uno RSA-2048 tarda unos 45 ms y uno RSA-3072 más de 100. Para emitir credenciales de vida corta o rotar claves en masa, el algoritmo postcuántico es entre dos y tres órdenes de magnitud más barato que RSA.
- **Firma.** ML-DSA-65 cuesta unas tres veces lo que RSA-2048 y algo menos que RSA-3072. Frente a ECDSA P-256 la diferencia es de unas 35 veces. Quien venga de RSA apenas lo notará; quien venga de ECDSA tiene que contarlo en los servicios que firman mucho, como terminadores TLS y emisores de tokens.
- **Verificación.** ML-DSA-65 verifica en unas 2,5 veces el tiempo de ECDSA P-256 y en unas 7 veces el de RSA-2048.

Estas cifras se mueven con la versión de la librería. OpenSSL 4.1 (octubre de 2026) incorpora optimizaciones específicas para ML-KEM y ML-DSA, y en una [medición publicada sobre un EPYC](https://dev.to/frankchu/openssl-410-shipped-today-i-built-it-and-measured-ml-kem-ml-dsa-and-dtls-13-4d24) ML-DSA-65 alcanza 2.719 firmas por segundo frente a 2.111 de RSA-2048 en la misma máquina. La implementación todavía tiene recorrido.

SLH-DSA queda fuera de la tabla porque juega en otra liga: firma mucho más despacio y sus firmas ocupan entre 8 y 50 KB. Tiene sentido para firmware y raíces de confianza, donde se firma poco y se quiere depender solo de funciones hash, no para un handshake.

Cualquiera puede repetir la medida en su hardware con `openssl speed -kem-algorithms -signature-algorithms` sobre OpenSSL 3.5 o posterior.

## Establecimiento de conexiones

El intercambio híbrido añade unos 2,3 KB y en torno a 0,15 ms de CPU por conexión nueva. Lo que da problemas es el tamaño: hoy el del ClientHello y, cuando lleguen, el de los certificados.

### TLS 1.3: intercambio de claves

El [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html) (agosto de 2026) fija los tres grupos híbridos. Con X25519MLKEM768 el cliente envía 1.216 bytes y el servidor 1.120, frente a 32 en cada sentido con X25519: 2.272 bytes más por handshake completo.

El efecto práctico es que el ClientHello ya no cabe en un único segmento TCP. Cuando Chrome lo activó en escritorio en 2024, el despliegue destapó fallos en productos intermedios que asumían lo contrario ([Chromium, mayo de 2024](https://blog.google/chromium/advancing-our-amazing-bet-on-asymmetric/)). Es lo primero que hay que probar en una red corporativa: balanceadores, cortafuegos con inspección TLS y proxies antiguos.

En rendimiento, la medida más citada es la de AWS sobre KMS: sin reutilizar conexiones, las transacciones por segundo bajaron de 108,7 a 106,2 (un 2,3 %); reutilizándolas, la caída fue del 0,05 %. El coste se paga una vez por conexión, así que el consejo de siempre (mantener conexiones vivas, reanudar sesiones) pesa ahora un poco más.

La adopción en el lado cliente es alta. El 73 % de las conexiones generadas por navegadores que llegan a Cloudflare ya negocian intercambio postcuántico. En el lado servidor el dato engaña: según [F5 Labs](https://www.f5.com/labs/articles/2026-state-of-pqc-on-the-web), el 54 % del millón de sitios principales lo soporta, pero la cifra baja al 22 % si se descuentan los dominios servidos por Cloudflare.

### TLS 1.3: autenticación

Aquí el salto es de otro tamaño. Un handshake web típico transporta dos claves públicas y cinco firmas, contando la cadena de certificados, la firma del propio handshake y las pruebas de transparencia. Con ECDSA P-256 son unos 450 bytes. Con ML-DSA-44 son 14,7 KB y con ML-DSA-65, 20,4 KB.

La ventana de congestión inicial de TCP ronda los 14,6 KB (diez segmentos). Un primer vuelo del servidor que la supere tiene que esperar un ACK para completarse, lo que supone una ida y vuelta más en cada conexión nueva. F5 lo ilustra con una cadena de tres certificados ML-DSA-65: 18,3 KB.

Por eso los navegadores no van a aceptar ML-DSA dentro de certificados X.509 tradicionales en la web pública. Chrome prepara un almacén de raíces separado que solo admitirá Merkle Tree Certificates, previsto para el tercer trimestre de 2027; Cloudflare y Let's Encrypt apuntan a emitir los primeros a comienzos de 2027. En noviembre de 2026 no había ni un solo certificado con clave postcuántica entre los 629 millones registrados en los logs de transparencia ([ctlogs.dev](https://ctlogs.dev/blog/post-quantum-tls-certificates)).

Mientras tanto llega un cambio con fecha: Chrome [dejará de confiar el 15 de marzo de 2027](https://blog.google/security/keeping-https-connections-safe-in-chrome/) en cadenas que contengan alguna CA con clave ECDSA P-256, y recomienda P-384 o RSA de 3.072 bits o más.

En PKI privada la situación es distinta. Se pueden emitir certificados ML-DSA hoy con OpenSSL 3.5 o con AD CS, y Firefox ya valida autenticación postcuántica contra CA privadas. El coste en bytes es el mismo, pero dentro de un centro de datos una ida y vuelta más rara vez importa.

### SSH

OpenSSH negocia mlkem768x25519-sha256 por defecto desde la versión 10.0 (abril de 2025) y desde la 10.1 avisa cuando el servidor no ofrece intercambio postcuántico. Las claves de host y de usuario siguen siendo clásicas casi en todas partes. La 10.6 (octubre de 2026) habilita el primer tipo de clave híbrido, ssh-mldsa44-ed25519 ([Help Net Security](https://www.helpnetsecurity.com/?p=387007)). Como las sesiones SSH son largas, el coste añadido no se nota; lo que sí aparece es el aviso al conectar contra electrónica de red y appliances con pilas SSH antiguas.

### IPsec e IKEv2

El RFC 9370 permite encadenar intercambios de clave adicionales y el [documento que define ML-KEM para IKEv2](https://datatracker.ietf.org/doc/draft-ietf-ipsecme-ikev2-mlkem/) está en la cola del editor de RFC, con implementaciones de Cisco, Palo Alto Networks, strongSwan y Apple. Las claves de ML-KEM-768 y ML-KEM-1024 pueden superar la MTU del camino, de modo que el intercambio puede necesitar más de un paquete IP por sentido. Los túneles duran horas y el impacto en rendimiento es inapreciable. La autenticación con certificados arrastra el mismo problema de PKI que TLS.

## Soporte en librerías criptográficas y sistemas operativos

Las primitivas están disponibles en todas las plataformas actuales. Lo que varía mucho es si vienen activadas, en qué versiones y si las aplicaciones realmente las usan.

| Plataforma | Establecimiento de clave | Firma | Qué viene activado |
| --- | --- | --- | --- |
| OpenSSL 3.5 LTS (abril 2025) y 4.x | ML-KEM-512/768/1024 | ML-DSA-44/65/87, SLH-DSA | X25519MLKEM768 en la lista de grupos TLS por defecto |
| RHEL 10.1 y posteriores | ML-KEM híbrido en OpenSSL, GnuTLS, NSS, Go y OpenSSH | ML-DSA en certificados y TLS | La política DEFAULT lo activa y lo prefiere; en RHEL 9.7 es opcional (DEFAULT:PQ) |
| Debian 13, Ubuntu 26.04 LTS | OpenSSL 3.5, OpenSSH 10.x | ML-DSA vía OpenSSL | Híbrido por defecto en TLS y SSH |
| Debian 12, Ubuntu 24.04 LTS | Solo sntrup761 en SSH | No | OpenSSL 3.0: sin PQ en TLS |
| Windows 11 24H2/25H2 y Server 2025 | ML-KEM en CNG y SymCrypt (noviembre 2025); híbrido en Schannel para TLS 1.3 (julio 2026) | ML-DSA en CNG; emisión en AD CS (mayo 2026) | Los grupos híbridos de Schannel vienen desactivados |
| iOS, iPadOS, macOS, tvOS, watchOS 26 | ML-KEM-768/1024 en CryptoKit; híbrido en TLS, IKEv2 y SSH | ML-DSA-65/87 en CryptoKit | TLS híbrido activo por defecto en URLSession y Network |
| Android 17 | Encapsulado en KeyMint en la hoja de ruta | ML-DSA-65/87 en Keystore, arranque verificado y firma de apps | Lo que use cada app; Chrome lleva su propia pila |
| Go | crypto/mlkem y X25519MLKEM768 por defecto desde 1.24; grupos con P-256 y P-384 desde 1.26 | ML-DSA en X.509 y TLS desde 1.27 | Activo sin tocar nada |
| Java | ML-KEM en JDK 24 (JEP 496); TLS híbrido en JDK 27 (JEP 527) | ML-DSA en JDK 24 (JEP 497) | X25519MLKEM768 el primero de la lista en JDK 27 |
| .NET 10 | MLKem | MLDsa, SlhDsa, ML-DSA compuesto | Depende del sistema: CNG con PQ u OpenSSL 3.5; sin soporte en macOS |
| OpenSSH | sntrup761 por defecto desde 9.0; mlkem768x25519 por defecto desde 10.0 | Híbrido ML-DSA-44 con Ed25519 desde 10.6 (octubre 2026) | Aviso desde 10.1 si la conexión no usa intercambio PQ |

Fuentes de la tabla: [Red Hat](https://www.redhat.com/en/blog/whats-new-post-quantum-cryptography-rhel-101), [Microsoft](https://techcommunity.microsoft.com/blog/microsoft-security-blog/new-windows-features-to-secure-today%E2%80%99s-data-in-a-post-quantum-world/4523370), [Apple](https://support.apple.com/guide/security/secc7c82e533/web), [Google](https://blog.google/security/security-for-the-quantum-era-implementing-post-quantum-cryptography-in-android/), [OpenJDK](https://openjdk.org/jeps/527), [.NET](https://devblogs.microsoft.com/dotnet/post-quantum-cryptography-in-dotnet/), [OpenSSH](https://www.openssh.org/pq.html) y la [comparativa práctica de AlmaForge](https://dev.to/almaforge/post-quantum-cryptography-in-practice-ssh-tls-go-postgresql-2bg) para las distribuciones.

Tres matices que la tabla no deja ver.

El primero: que el sistema operativo lo soporte no significa que la aplicación lo use. Un binario Go lleva su TLS compilado dentro, así que actualizar OpenSSL en el host no cambia nada en kubectl, Helm o Terraform. Una JVM anterior a la 27 no negocia híbrido aunque el sistema sí pueda. En macOS, el curl del sistema sigue enlazado con LibreSSL y no negocia grupos PQ, mientras que las apps que usan URLSession sí lo hacen. PostgreSQL 18 mantiene `X25519:prime256v1` en `ssl_groups`, de modo que el híbrido hay que añadirlo a mano.

El segundo: las imágenes base LTS anteriores a 2025 siguen con OpenSSL 3.0. Cualquier contenedor que parta de Ubuntu 24.04 o Debian 12 se queda sin ML-KEM en TLS salvo que se compile OpenSSL aparte o se cambie de base.

El tercero: en Windows el soporte existe pero hay que encenderlo. Los grupos híbridos de Schannel vienen desactivados, solo funcionan con TLS 1.3 y solo en Windows 11 24H2 o posterior y Server 2025. Las aplicaciones que usan CryptoAPI heredado o CSP antiguos no pueden usar ML-KEM ni ML-DSA, y AD CS no se actualiza en caliente: hace falta una jerarquía de CA paralela.

En hardware, el TCG publicó en marzo de 2026 la especificación [TPM 2.0 v1.85](https://trustedcomputinggroup.org/new-computing-specification-implements-pqc-measures-to-protect-users-from-quantum-attacks/) con ML-KEM y ML-DSA. Los TPM ya instalados en el parque de equipos son anteriores.

## Autenticación en el ámbito doméstico

En casa, el cifrado del tráfico web y de la mensajería ya es postcuántico sin que el usuario haga nada. La autenticación (la contraseña del Wi-Fi, las passkeys) sigue siendo clásica.

| Protocolo | Estado en diciembre de 2026 | Lo que falta |
| --- | --- | --- |
| Navegación web (TLS 1.3) | Intercambio híbrido activo por defecto en los navegadores principales y en las apps de iOS 26 | Certificados postcuánticos, que llegarán con Merkle Tree Certificates a lo largo de 2027 |
| Wi-Fi personal (WPA2-PSK, WPA3-SAE) | La especificación WPA3 v4.0 (octubre de 2026) no incluye ningún mecanismo postcuántico | IEEE 802.11bt: borrador 1.0 votado en septiembre de 2026 y aprobación final prevista hacia 2028 |
| Passkeys (FIDO2, WebAuthn) | ES256 en todas las plataformas. El RFC 9964 (mayo de 2026) registra ML-DSA para COSE y 1Password ya crea passkeys ML-DSA si el sitio las pide | Apple, Google y Microsoft no han anunciado soporte; ninguna llave hardware certificada lo incluye |
| Mensajería | iMessage con PQ3 desde iOS 17.4; Signal con PQXDH desde 2023 y con el trinquete SPQR desde octubre de 2025 | Depende de cada aplicación |
| VPN personal | Mullvad activa túneles resistentes por defecto en escritorio; Tailscale 1.106 añade ML-KEM-768 al handshake; el cliente IKEv2 de iOS y macOS 26 negocia intercambio postcuántico | WireGuard no negocia algoritmos por diseño: las soluciones pasan por inyectar una clave precompartida obtenida por otro canal |
| SSH (NAS, Raspberry Pi, servidores caseros) | Intercambio híbrido por defecto con OpenSSH 9.0 o posterior | Firmware antiguos de routers y NAS |

Fuentes: [Apple](https://support.apple.com/guide/security/secc7c82e533/web), [análisis de WPA3 y 802.11bt](https://qdaycountdown.com/is-wpa3-quantum-safe/), [estado de las passkeys](https://www.corbado.com/blog/are-passkeys-quantum-safe), [Signal](https://signal.org/blog/spqr/), [Mullvad](https://mullvad.net/en/blog/quantum-resistant-tunnels-are-now-the-default-on-desktop), [Tailscale](https://tailscale.com/blog/pqc-key-exchange).

Dos aclaraciones para no sacar conclusiones equivocadas.

Sobre el Wi-Fi: WPA2-Personal no tiene ningún paso de clave pública, así que un ordenador cuántico le añade poco. Quien grabe el handshake y conozca o adivine la contraseña ya puede descifrar hoy. WPA3 añadió secreto hacia adelante y resistencia a ataques de diccionario fuera de línea, y ambas propiedades descansan en curvas elípticas. Con un ordenador cuántico WPA3 no queda peor que WPA2, pero pierde lo que había ganado. En la práctica, la confidencialidad a largo plazo de una red doméstica se juega en la capa de arriba: casi todo lo que circula va dentro de TLS.

Sobre las passkeys: el riesgo no es el de "recolectar ahora, descifrar después". La clave pública de una passkey se guarda en el servicio; quien la obtenga en una filtración podría, con un ordenador cuántico futuro, derivar la privada y falsificar inicios de sesión. La resistencia al phishing no se ve afectada. Migrar exige que autenticador y servicio soporten ML-DSA a la vez, y las llaves físicas actuales no admiten actualización de firmware.

## Autenticación en la empresa

En la empresa casi todo cuelga de una PKI interna y de Kerberos, y ninguno de los dos tiene todavía un camino postcuántico completo.

| Protocolo | Estado en diciembre de 2026 | Bloqueo principal |
| --- | --- | --- |
| Kerberos (Active Directory, MIT, Heimdal) | El núcleo es simétrico y no le afecta el algoritmo de Shor. La parte vulnerable es PKINIT: inicio de sesión con tarjeta y Windows Hello for Business | PKINIT con ML-KEM es un borrador individual en el IETF; Windows no admite todavía inicio de sesión con tarjeta postcuántica |
| PKI interna | AD CS emite certificados ML-DSA desde mayo de 2026 en Windows Server 2025; OpenSSL 3.5, GnuTLS y NSS los manejan | AD CS exige una jerarquía paralela; las firmas compuestas y ML-KEM quedan para una fase posterior |
| 802.1X con EAP-TLS | Hereda lo que soporten las pilas TLS del suplicante y del servidor RADIUS | Los certificados grandes multiplican los fragmentos EAP |
| SAML, OIDC y JWT | El RFC 9964 define ML-DSA para JOSE y COSE; hay soporte en algunas librerías (panva/jose, go-jose, Microsoft.IdentityModel) | Keycloak no firma con ML-DSA en ninguna versión publicada; Entra ID, Okta y Google no lo han anunciado |
| VPN IPsec (IKEv2) | Intercambio ML-KEM implementado por Cisco, Palo Alto Networks, strongSwan y Apple | Autenticación por certificado; equipos que ya no reciben firmware |
| SSH | Intercambio resuelto desde OpenSSH 10.0 | Claves de host, de usuario y certificados SSH siguen siendo clásicos; el tipo híbrido llega con la 10.6 |
| Tarjetas, tokens y TPM | TPM 2.0 v1.85 (marzo de 2026) incorpora ML-KEM y ML-DSA; Yubico abrió una beta de pruebas en noviembre de 2026 | Las llaves desplegadas no se actualizan: hay que reponer hardware |
| Firma de código y de paquetes | Android 17 lleva ML-DSA al arranque verificado y a la firma de apps; Red Hat firma sus RPM con una clave híbrida ML-DSA-87 y Ed448 | HSM y cadenas de herramientas de firma propias |

Fuentes: [borrador PKINIT](https://datatracker.ietf.org/doc/html/draft-bokovoy-kitten-pkinit-pqc-00), [Silverfort](https://www.silverfort.com/blog/post-quantum-smartcard-authentication/), [PKI Solutions](https://www.pkisolutions.com/planning-a-quantum-safe-ad-cs-pki/), [Phase Two sobre Keycloak](https://phasetwo.io/blog/keycloak-post-quantum-nsa-advisory/), [librerías JOSE](https://jamilxt.com/blog/post-quantum-readiness-for-application-security), [TCG](https://trustedcomputinggroup.org/new-computing-specification-implements-pqc-measures-to-protect-users-from-quantum-attacks/), [Red Hat](https://www.redhat.com/en/blog/whats-new-post-quantum-cryptography-rhel-101).

### Kerberos y Active Directory

El intercambio de tickets de Kerberos usa criptografía simétrica. Con AES-256, el algoritmo de Grover deja un margen de 128 bits, que es suficiente. Lo que sí depende de RSA o de curvas elípticas es PKINIT, es decir, el inicio de sesión con tarjeta inteligente y Windows Hello for Business.

La paradoja es incómoda: los métodos que hoy consideramos fuertes, los basados en certificado y resistentes al phishing, son justo los vulnerables a un ordenador cuántico. No es motivo para volver a la contraseña, pero sí marca dónde hay dependencia directa del fabricante. Microsoft adelantó en junio de 2026 el objetivo de su programa Quantum Safe de 2033 a 2029 ([resumen](https://www.encryptionconsulting.com/an-inside-look-at-microsofts-quantum-safe-program/)), y hasta que PKINIT y Hello tengan versión postcuántica no hay nada que el administrador pueda activar.

### 802.1X y RADIUS

EAP-TLS transporta el handshake TLS troceado en mensajes EAP, y cada fragmento exige un acuse del suplicante. Con el tamaño de fragmento por defecto de FreeRADIUS (1.024 bytes), una cadena clásica se resuelve en tres o cuatro fragmentos. Un vuelo de servidor con dos certificados ML-DSA-65 y su firma ronda los 15 KB: unos quince fragmentos, cada uno con su ida y vuelta entre suplicante, punto de acceso y RADIUS.

En una autenticación inicial es tolerable. En itinerancia con reautenticación completa se nota, y obliga a apoyarse en caché de PMK, itinerancia rápida y reanudación de sesión. Sobre UDP, además, los paquetes RADIUS grandes ya son hoy una fuente conocida de fallos por fragmentación IP, lo que empuja hacia RADIUS sobre TLS.

## Qué supone la migración en una infraestructura real

Con los tamaños y los tiempos anteriores se puede hacer una cuenta de servilleta. Tomo como referencia un servicio que termina 1.000 conexiones TLS nuevas por segundo; todo escala linealmente.

| Elemento | Hoy | Con postcuántico | Efecto a 1.000 conexiones nuevas por segundo |
| --- | --- | --- | --- |
| Intercambio de claves (X25519 a X25519MLKEM768) | 64 bytes | 2.336 bytes | Unos 18 Mbit/s más y un 2 % de un núcleo en el servidor |
| Firma del handshake (ECDSA P-256 a ML-DSA-65) | 25 µs | 920 µs | Cerca de un núcleo más; unos 0,6 si se venía de RSA-2048 |
| Datos de autenticación por handshake | 0,45 KB | 20,4 KB | Unos 160 Mbit/s más y una ida y vuelta adicional por conexión |
| Verificación en el cliente (cinco firmas) | 0,36 ms | 0,9 ms | Inapreciable en un PC; a tener en cuenta en dispositivos pequeños |

La primera fila es lo que ya se puede desplegar y sale casi gratis. Las otras tres describen lo que costará la autenticación cuando llegue, y explican por qué la web pública no va a usar cadenas X.509 con ML-DSA tal cual.

Hay tres sitios donde la cuenta sale peor de lo que parece.

**Tokens.** Una firma ES256 ocupa 86 caracteres en base64url. Una ML-DSA-44 ocupa 3.227 y una ML-DSA-65, 4.412. Un JWT de 1 KB pasa a más de 5 KB. nginx y Apache limitan por defecto cada cabecera a unos 8 KB, así que un token en `Authorization` cabe, pero dos en una cookie ya no. En el lado de la CPU el cambio relevante es la verificación: validar RS256 cuesta unos 24 µs y validar ML-DSA-65 unos 180. Una pasarela que valide 10.000 peticiones por segundo pasa de un cuarto de núcleo a casi dos si no cachea resultados.

**Enlaces estrechos y dispositivos pequeños.** Dos kilobytes más por conexión no son nada en un centro de datos y sí lo son en NB-IoT, LoRa o un enlace por satélite. Allí donde cada conexión es nueva y cada byte se paga, conviene mirar la reanudación de sesiones y las claves precompartidas antes que los certificados.

**Hardware.** Lo que está en software se actualiza. Lo que está en silicio se repone: HSM cuyo firmware no reciba ML-DSA, TPM anteriores a la especificación 1.85, tarjetas inteligentes, llaves FIDO y electrónica de red con pilas SSH o IKE congeladas. Esta partida es la que conviene presupuestar pronto, porque depende de ciclos de compra y no de ventanas de mantenimiento.

Por orden de dificultad, de más a menos:

1. Lo que no se controla: el proveedor de identidad, el fabricante del HSM, los appliances y los sistemas operativos que no van a recibir estas funciones.
2. La PKI: jerarquía paralela, perfiles y plantillas nuevos, OCSP con respuestas de más de 3 KB y certificados de unos 6 KB en directorios y tarjetas.
3. Los tamaños que el código y la configuración dan por fijos: columnas de base de datos, límites de cabeceras, buffers de firmware, MTU y fragmentos EAP.
4. La CPU, que es lo último que va a doler.

NIST recuerda en el IR 8547 que las transiciones criptográficas anteriores han llevado entre diez y veinte años desde la estandarización hasta la adopción completa. Para los sistemas de riesgo alto quedan cuatro.

## Por dónde empezar

Nada de lo siguiente requiere esperar a que el ecosistema madure.

1. **Inventario criptográfico.** Dónde hay RSA y curvas elípticas: terminaciones TLS, claves SSH, certificados, tokens, firma de código, VPN. Y qué datos necesitan seguir siendo confidenciales dentro de diez años. Es además lo que pide la hoja de ruta del CCN antes del 31 de mayo de 2027.
2. **Activar el intercambio híbrido.** TLS 1.3 en todas partes y X25519MLKEM768 donde la pila lo permita: OpenSSL 3.5, Go 1.24, JDK 27, los grupos de Schannel en Windows y OpenSSH 10. Es el único cambio que protege frente al tráfico que se está capturando hoy.
3. **Probar el camino completo.** Un ClientHello de dos segmentos tiene que atravesar balanceadores, cortafuegos con inspección y proxies. Los fallos aparecen en equipos intermedios, no en los extremos.
4. **Revisar las cadenas de los certificados públicos.** Desde el 15 de marzo de 2027 Chrome no aceptará cadenas en las que alguna CA tenga clave P-256. De paso conviene mover las claves de servidor a P-384 o a RSA de 3.072 bits.
5. **Montar una PKI de laboratorio con ML-DSA** en paralelo a la de producción y pasar por ella mTLS, EAP-TLS y firma de código. Es la forma más barata de descubrir qué se rompe con certificados de 6 KB.
6. **Buscar tamaños fijos.** Columnas, cabeceras, buffers, MTU. Un `VARCHAR(512)` para una clave pública es un problema que hoy nadie ve.
7. **Pedir hoja de ruta a los proveedores** y llevarla a los pliegos de compra: proveedor de identidad, HSM, VPN, electrónica de red, tarjetas.
8. **Diseñar para cambiar de algoritmo.** Los híbridos existen porque nadie descarta sorpresas, y la semana del 30 de noviembre lo ha recordado. Que el algoritmo sea configuración y no código es lo que permitirá pasar a HQC, a FN-DSA o a lo que venga sin repetir todo el proyecto.

El resumen cabe en dos frases. El cifrado postcuántico ya está disponible en casi todo lo que se actualiza con regularidad y cuesta poco activarlo. La autenticación postcuántica todavía no está lista en ningún protocolo de uso masivo, y el trabajo útil hasta que lo esté consiste en saber qué se tiene, quitar lo que impide cambiar y probar con tiempo.

## Referencias

**Calendarios y normativa**

- NIST, [IR 8547: Transition to Post-Quantum Cryptography Standards](https://csrc.nist.gov/pubs/ir/8547/final), versión final, 27 de octubre de 2026.
- Comisión Europea y Grupo de Cooperación NIS, [A Coordinated Implementation Roadmap for the Transition to Post-Quantum Cryptography](https://digital-strategy.ec.europa.eu/en/library/coordinated-implementation-roadmap-transition-post-quantum-cryptography), junio de 2025.
- CCN, [Hoja de ruta de la transición a criptografía postcuántica en España](https://www.ccn.cni.es/index.php/es/docman/documentos-publicos/boletines-pytec/531-hoja-de-ruta-de-la-transicion-a-criptografia-postcuantica-en-espana/file), noviembre de 2026.
- NSA, [aviso del 2 de diciembre de 2026](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/).
- NCSC, [declaración sobre la investigación reciente en retículas](https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research).

**Estándares**

- NIST [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) (ML-KEM), [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) (ML-DSA) y [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) (SLH-DSA).
- IETF [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html), grupos híbridos para TLS 1.3.
- IETF [RFC 9881](https://www.rfc-editor.org/rfc/rfc9881.html) y [RFC 9935](https://www.rfc-editor.org/rfc/rfc9935.html), ML-DSA y ML-KEM en X.509.
- IETF [RFC 9964](https://www.rfc-editor.org/rfc/rfc9964.html), ML-DSA para JOSE y COSE.
- IETF [RFC 9370](https://www.rfc-editor.org/rfc/rfc9370.html) y [draft-ietf-ipsecme-ikev2-mlkem](https://datatracker.ietf.org/doc/draft-ietf-ipsecme-ikev2-mlkem/), IKEv2.
- IETF [draft-bokovoy-kitten-pkinit-pqc](https://datatracker.ietf.org/doc/html/draft-bokovoy-kitten-pkinit-pqc-00), PKINIT con ML-KEM.

**Plataformas y librerías**

- Red Hat, [What's new in post-quantum cryptography in RHEL 10.1](https://www.redhat.com/en/blog/whats-new-post-quantum-cryptography-rhel-101).
- Microsoft, [New Windows features to secure today's data in a post-quantum world](https://techcommunity.microsoft.com/blog/microsoft-security-blog/new-windows-features-to-secure-today%E2%80%99s-data-in-a-post-quantum-world/4523370) y [Post-Quantum Cryptography in .NET](https://devblogs.microsoft.com/dotnet/post-quantum-cryptography-in-dotnet/).
- Apple, [Quantum-secure cryptography in Apple operating systems](https://support.apple.com/guide/security/secc7c82e533/web).
- Google, [Implementing post-quantum cryptography in Android](https://blog.google/security/security-for-the-quantum-era-implementing-post-quantum-cryptography-in-android/).
- OpenJDK, [JEP 527](https://openjdk.org/jeps/527). Go, [valores por defecto de crypto/tls](https://tip.golang.org/src/crypto/tls/defaults.go). OpenSSH, [Post-Quantum Cryptography](https://www.openssh.org/pq.html).
- AlmaForge, [Post-quantum cryptography in practice: SSH, TLS, Go, PostgreSQL](https://dev.to/almaforge/post-quantum-cryptography-in-practice-ssh-tls-go-postgresql-2bg).
- TCG, [TPM 2.0 v1.85](https://trustedcomputinggroup.org/new-computing-specification-implements-pqc-measures-to-protect-users-from-quantum-attacks/).

**Medidas y adopción**

- AWS, [ML-KEM post-quantum TLS now supported in AWS KMS, ACM and Secrets Manager](https://aws.amazon.com/blogs/security/ml-kem-post-quantum-tls-now-supported-in-aws-kms-acm-and-secrets-manager).
- Chromium, [Advancing our amazing bet on asymmetric cryptography](https://blog.google/chromium/advancing-our-amazing-bet-on-asymmetric/) y [Keeping HTTPS connections safe in Chrome](https://blog.google/security/keeping-https-connections-safe-in-chrome/).
- Cloudflare, [hoja de ruta de abril de 2026](https://blog.cloudflare.com/post-quantum-roadmap/), [Post-quantum cryptography is still safe](https://blog.cloudflare.com/pq-is-still-safe/) y [Project Quantum Leap](https://blog.cloudflare.com/project-quantum-leap/).
- F5 Labs, [2026 State of PQC on the Web](https://www.f5.com/labs/articles/2026-state-of-pqc-on-the-web).
- ctlogs.dev, [datos de emisión de certificados de noviembre de 2026](https://ctlogs.dev/blog/post-quantum-tls-certificates).
- Frank Chu, [medidas con OpenSSL 4.1.0](https://dev.to/frankchu/openssl-410-shipped-today-i-built-it-and-measured-ml-kem-ml-dsa-and-dtls-13-4d24).

**Autenticación**

- Corbado, [Are passkeys quantum safe?](https://www.corbado.com/blog/are-passkeys-quantum-safe)
- Secria, [Is WPA3 quantum safe?](https://qdaycountdown.com/is-wpa3-quantum-safe/)
- Silverfort, [Post-quantum smartcard authentication](https://www.silverfort.com/blog/post-quantum-smartcard-authentication/). PKI Solutions, [Planning a quantum-safe AD CS PKI](https://www.pkisolutions.com/planning-a-quantum-safe-ad-cs-pki/).
- Phase Two, [Keycloak and the NSA post-quantum advisory](https://phasetwo.io/blog/keycloak-post-quantum-nsa-advisory/).
- Signal, [Signal Protocol and post-quantum ratchets](https://signal.org/blog/spqr/). Tailscale, [Post-quantum key exchange in Tailscale v1.106](https://tailscale.com/blog/pqc-key-exchange).
