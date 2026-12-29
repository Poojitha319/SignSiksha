import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;

class SignGuess {
  final String letter;
  final double confidence;

  SignGuess({required this.letter, required this.confidence});

  factory SignGuess.fromJson(Map<String, dynamic> json) {
    return SignGuess(
      letter: json['letter'],
      confidence: (json['confidence'] as num).toDouble(),
    );
  }
}

class SignService {
  String getBaseUrl() {
    if (Platform.isAndroid) {
      return 'http://10.0.2.2:3000';
    } else if (Platform.isIOS) {
      return 'http://127.0.0.1:3000';
    } else {
      return 'http://192.168.116.155:3000';
    }
  }

  Future<SignGuess> recognise(File photo) async {
    final request = http.MultipartRequest(
      'POST',
      Uri.parse('${getBaseUrl()}/api/predict/'),
    );
    request.files.add(await http.MultipartFile.fromPath('image', photo.path));

    final response = await http.Response.fromStream(await request.send());
    final Map<String, dynamic> body = json.decode(response.body);
    if (response.statusCode != 200) {
      throw Exception(body['error'] ?? 'Could not read the sign');
    }
    return SignGuess.fromJson(body);
  }
}
