-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Servidor: 127.0.0.1
-- Tiempo de generación: 21-04-2026 a las 22:45:51
-- Versión del servidor: 10.4.32-MariaDB
-- Versión de PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Base de datos: `loteria_db_baloto`
--

-- --------------------------------------------------------

--
-- Estructura de tabla para la tabla `recomendaciones_baloto`
--

CREATE TABLE `recomendaciones_baloto` (
  `id_recomendacion` int(11) NOT NULL,
  `tipo_sorteo` varchar(20) NOT NULL,
  `estrategia` varchar(50) DEFAULT NULL,
  `b1` int(11) NOT NULL,
  `b2` int(11) NOT NULL,
  `b3` int(11) NOT NULL,
  `b4` int(11) NOT NULL,
  `b5` int(11) NOT NULL,
  `super_balota` int(11) NOT NULL,
  `fecha_generacion` timestamp NOT NULL DEFAULT current_timestamp(),
  `metodo` varchar(20) DEFAULT 'Estadistica'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Volcado de datos para la tabla `recomendaciones_baloto`
--

INSERT INTO `recomendaciones_baloto` (`id_recomendacion`, `tipo_sorteo`, `estrategia`, `b1`, `b2`, `b3`, `b4`, `b5`, `super_balota`, `fecha_generacion`, `metodo`) VALUES
(1, 'Baloto', 'Caliente', 4, 9, 13, 17, 21, 11, '2026-04-15 01:52:30', 'Estadistica'),
(2, 'Baloto', 'Tibia', 3, 10, 23, 26, 30, 5, '2026-04-15 01:52:30', 'Estadistica'),
(3, 'Baloto', 'Fria', 2, 5, 12, 34, 43, 9, '2026-04-15 01:52:30', 'Estadistica'),
(4, 'Revancha', 'Caliente', 2, 3, 5, 22, 37, 11, '2026-04-15 01:52:30', 'Estadistica'),
(5, 'Revancha', 'Tibia', 4, 11, 23, 28, 40, 8, '2026-04-15 01:52:30', 'Estadistica'),
(6, 'Revancha', 'Fria', 10, 19, 32, 34, 43, 2, '2026-04-15 01:52:30', 'Estadistica'),
(7, 'Baloto', 'Caliente', 5, 9, 21, 28, 43, 3, '2026-04-21 02:53:21', 'Estadistica'),
(8, 'Baloto', 'Tibia', 1, 20, 27, 29, 37, 9, '2026-04-21 02:53:21', 'Estadistica'),
(9, 'Baloto', 'Fria', 6, 12, 16, 24, 36, 5, '2026-04-21 02:53:21', 'Estadistica'),
(10, 'Revancha', 'Caliente', 1, 4, 32, 34, 43, 12, '2026-04-21 02:53:21', 'Estadistica'),
(11, 'Revancha', 'Tibia', 8, 27, 36, 37, 42, 8, '2026-04-21 02:53:21', 'Estadistica'),
(12, 'Revancha', 'Fria', 10, 11, 23, 25, 30, 13, '2026-04-21 02:53:21', 'Estadistica'),
(13, 'Baloto', 'IA_Optimizado', 5, 9, 21, 28, 42, 11, '2026-04-21 02:53:32', 'Machine Learning'),
(14, 'Revancha', 'IA_Optimizado', 4, 5, 16, 33, 34, 3, '2026-04-21 02:53:43', 'Machine Learning');

--
-- Índices para tablas volcadas
--

--
-- Indices de la tabla `recomendaciones_baloto`
--
ALTER TABLE `recomendaciones_baloto`
  ADD PRIMARY KEY (`id_recomendacion`);

--
-- AUTO_INCREMENT de las tablas volcadas
--

--
-- AUTO_INCREMENT de la tabla `recomendaciones_baloto`
--
ALTER TABLE `recomendaciones_baloto`
  MODIFY `id_recomendacion` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
