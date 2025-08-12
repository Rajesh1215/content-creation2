
Backgrounds ={
    "image":{
        "simple-plain-images":[],
        "complex-images":[],
    },
    "video":{
        "simple-plain-videos":[],
        "complex-videos":[],
    },
}
INTROS = {
    "intro_0":{
        "scenery":"""
        no zoom out in just not video mostly used to highlight in texts
        """,
    },
    "intro_1": {
        "scenery":"""
        zoom_out by default zoomed in 2.5 zoom out in 0.3 seconds normal text displayed in subtitles mostly used for normal intro hooks directly going to the point,
        casual greetings like (eg:- hi this is zack etc.., good morning), variations can subtext text, zoom out by leaving some length and slides , zoom in by slowly 
        """,

        "configs":{
            "only-zoom-out":[
                {'time': 0.0, 'zoom': 3.0, 'center': (0.5, 0.5), 'type': 'static'},
                {'time': 0.0, 'zoom': 1.0, 'center': (0.5, 0.5), 'type': 'dynamic', 'duration':"given", 'speed': 'ease_out'}
            ],
            "zoom-out-zoom-in-slightly":[
                {'time': 0.0, 'zoom': 3.0, 'center': (0.5, 0.5), 'type': 'static'},
                {'time': 0.0, 'zoom': 1.0, 'center': (0.5, 0.5), 'type': 'dynamic', 'duration':0.3, 'speed': 'ease_out'},
                {'time': 0.3, 'zoom': 2, 'center': (0.5, 0.5), 'type': 'dynamic', 'duration':"given", 'speed': 'ease_in'},
            ],
            "zoom-out-zoom-in-slides-right":[
                {'time': 0.0, 'zoom': 3.0, 'center': (0.4, 0.5), 'type': 'static'},
                {'time': 0.0, 'zoom': 1, 'center': (0.4, 0.5), 'type': 'dynamic', 'duration': 0.3, 'speed': 'ease_out'},
                {'time': 0.3, 'zoom': 1.3, 'center': (0.6, 0.5), 'type': 'dynamic', 'duration':"given", 'speed': 'ease_in'},
            ],
            "slow-zoom-out-zoom-in-slides-right":[
                {'time': 0.0, 'zoom': 1.5, 'center': (0.5, 0.5), 'type': 'static'},
                {'time': 0.0, 'zoom': 1, 'center': (0.5, 0.5), 'type': 'dynamic', 'duration': "given", 'speed': 'ease_out'},
            ]
        },
        "Text_Kind":"any"
    },
    "intro_2":{
        "scenery":""" 
            A special effect in a 0.2 secs then avatar came into scene and have some zoom and text varieties
        """,
        "configs":{
            "special-effect":{
                "special-video1":[
                ],
                "special-choose":[
                    "random","one particular"
                ],
                "special-effect-type":[
                "speed","blur","glow-light"
                 ],
                "actual-video":"path",
                "spea]cial-overlay-video":[],
                "special-overlay-video-duration":0.2,
                "special-overlay-choose":[
                    "random","one particular","none"
                ],
                "slight-zoom-face":["true","false"],
            },

        }
    },
    "intro_3":{
        "scenery":"""
        "bg-blur a text or images are in centers and compares or relates two keywords 
        """,
        "configs":{
            "bg-blur":[
                "true","false"
            ],
            "type":[
                "text","image"
            ],
            "way":["direct >,<,=", "any conjunctions and prepositions","vs"],
            "term":["list specific terms of comparisions and prepositions, conjunctions, etc.."]
        }
    }
}

Textuals_intros = [
    "came-as":[
        "fades-in(left,right,up,down)",
        "zoom-out(left,right,up,down)",
        "slide-in(left,right,up,down)-(letter,words,sentence)",
        "typein",
        "direct appearance"
    ],
    "content":["single word","a statement/question/sentence","one highlight in senctance","2 highlights in sentence"],
    "appearance":["single line","double line","multiple words"],
    "hilation" :["making a specific word different","some specific words different"],
    "actual-text":"full/highlighted text",
    
]
"""
INTRO STANDARDS

INPUT :- Background, Explainer clip, Mask of explainer clip, Zoom config, Blur config, Glow config, Text config, overlay config list

intro templates :- Zoom template works, a speedup,gloom,blur and zoom template, textual represents static motions behinds, comparative textual represents

"""