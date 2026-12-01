import 'package:dio/dio.dart';

import '../config.dart';
import '../storage/token_storage.dart';
import 'api_exception.dart';

/// Cliente HTTP da API do Grimório 5e.
///
/// - Coloca o token salvo no cabeçalho `Authorization` de toda requisição.
/// - Converte qualquer erro do Dio em [ApiException], para as telas tratarem um tipo só.
///
/// Os repositórios usam [get], [post], [patch] e [delete], que devolvem o JSON já decodificado.
class ApiClient {
  ApiClient({required TokenStorage tokenStorage, Dio? dio, String? baseUrl})
      : _dio = dio ??
            Dio(BaseOptions(
              baseUrl: '${baseUrl ?? Config.apiUrl}/api/v1',
              connectTimeout: Config.timeoutConexao,
              receiveTimeout: Config.timeoutConexao,
              contentType: Headers.jsonContentType,
            )) {
    _dio.interceptors.add(InterceptorsWrapper(
      onRequest: (opcoes, handler) async {
        final token = await tokenStorage.ler();
        if (token != null) opcoes.headers['Authorization'] = 'Bearer $token';
        handler.next(opcoes);
      },
    ));
  }

  final Dio _dio;

  Future<dynamic> get(String caminho, {Map<String, dynamic>? query}) =>
      _executar(() => _dio.get(caminho, queryParameters: query));

  Future<dynamic> post(String caminho, [Object? corpo]) => _executar(() => _dio.post(caminho, data: corpo));

  Future<dynamic> patch(String caminho, Object corpo) => _executar(() => _dio.patch(caminho, data: corpo));

  Future<dynamic> delete(String caminho) => _executar(() => _dio.delete(caminho));

  Future<dynamic> _executar(Future<Response<dynamic>> Function() requisicao) async {
    try {
      return (await requisicao()).data;
    } on DioException catch (e) {
      throw ApiException.deDio(e);
    }
  }
}
