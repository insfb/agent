const express = require('express');
const bodyParser = require('body-parser');

const app = express();
const port = 8001;

app.use(bodyParser.json());

// 城市编码映射（示例）
const cityCodes = {
    "北京": "101010100",
    "上海": "101020100",
    "广州": "101280101",
    "深圳": "101280601",
    "成都": "101270101",
    "杭州": "101210101",
    "武汉": "101200101",
    "西安": "101110101",
    "南京": "101190101",
    "重庆": "101040100"
};

// 模拟天气数据
const mockWeatherData = {
    "101270101": {
        "code": "200",
        "now": {
            "temp": "25",
            "text": "晴",
            "windDir": "南风",
            "windScale": "3",
            "humidity": "60",
            "pressure": "1013",
            "vis": "10",
            "cloud": "10",
            "dew": "18"
        }
    },
    "101010100": {
        "code": "200",
        "now": {
            "temp": "22",
            "text": "多云",
            "windDir": "北风",
            "windScale": "2",
            "humidity": "50",
            "pressure": "1015",
            "vis": "8",
            "cloud": "50",
            "dew": "15"
        }
    },
    "101020100": {
        "code": "200",
        "now": {
            "temp": "24",
            "text": "阴",
            "windDir": "东风",
            "windScale": "3",
            "humidity": "65",
            "pressure": "1012",
            "vis": "6",
            "cloud": "70",
            "dew": "19"
        }
    }
};

// 获取实时天气
app.post('/get_current_weather', (req, res) => {
    const { city } = req.body;
    console.log(`获取${city}的实时天气`);
    
    if (!city) {
        return res.json({ code: "400", message: "缺少城市参数" });
    }
    
    const cityCode = cityCodes[city];
    if (!cityCode) {
        return res.json({ code: "404", message: "城市未找到" });
    }
    
    const weatherData = mockWeatherData[cityCode] || {
        "code": "200",
        "now": {
            "temp": "20",
            "text": "多云",
            "windDir": "北风",
            "windScale": "2",
            "humidity": "50",
            "pressure": "1015",
            "vis": "8",
            "cloud": "50",
            "dew": "15"
        }
    };
    
    res.json(weatherData);
});

// 获取天气预报
app.post('/get_weather_forecast', (req, res) => {
    const { city } = req.body;
    console.log(`获取${city}的天气预报`);
    
    if (!city) {
        return res.json({ code: "400", message: "缺少城市参数" });
    }
    
    const cityCode = cityCodes[city];
    if (!cityCode) {
        return res.json({ code: "404", message: "城市未找到" });
    }
    
    const forecastData = {
        "code": "200",
        "daily": [
            {
                "date": new Date().toISOString().split('T')[0],
                "tempMax": "25",
                "tempMin": "18",
                "textDay": "晴",
                "textNight": "多云",
                "windDirDay": "南风",
                "windScaleDay": "3",
                "humidity": "60"
            },
            {
                "date": new Date(Date.now() + 86400000).toISOString().split('T')[0],
                "tempMax": "24",
                "tempMin": "17",
                "textDay": "多云",
                "textNight": "阴",
                "windDirDay": "东风",
                "windScaleDay": "2",
                "humidity": "55"
            },
            {
                "date": new Date(Date.now() + 172800000).toISOString().split('T')[0],
                "tempMax": "23",
                "tempMin": "16",
                "textDay": "阴",
                "textNight": "小雨",
                "windDirDay": "东南风",
                "windScaleDay": "3",
                "humidity": "70"
            }
        ]
    };
    
    res.json(forecastData);
});

// 搜索城市
app.post('/search_city', (req, res) => {
    const { keyword } = req.body;
    console.log(`搜索城市: ${keyword}`);
    
    if (!keyword) {
        return res.json({ code: "400", message: "缺少关键词参数" });
    }
    
    const matchingCities = Object.keys(cityCodes).filter(city => 
        city.includes(keyword)
    );
    
    const locationData = matchingCities.map(city => ({
        "name": city,
        "id": cityCodes[city],
        "lat": "39.904989",
        "lon": "116.405285",
        "adm2": city,
        "adm1": "北京市",
        "country": "中国"
    }));
    
    res.json({ code: "200", location: locationData });
});

app.listen(port, () => {
    console.log(`Weather MCP Server running on port ${port}`);
});
